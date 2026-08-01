from datetime import datetime, timezone
from typing import List, Optional
from bson import ObjectId
from fastapi import HTTPException, status
from app.database.connection import get_database
from app.utils.helpers import generate_conversation_id
from app.models.message import MessageInDB, MessageResponse
from app.models.conversation import ConversationResponse
from app.services.auth_service import AuthService

class ChatService:
    @staticmethod
    def _format_message(doc: dict) -> dict:
        return {
            "id": str(doc["_id"]),
            "conversation_id": doc["conversation_id"],
            "sender": doc["sender"],
            "receiver": doc["receiver"],
            "content": doc["content"],
            "timestamp": doc.get("timestamp", datetime.now(timezone.utc).isoformat()),
            "is_edited": doc.get("is_edited", False),
            "is_deleted": doc.get("is_deleted", False),
            "reply_to": doc.get("reply_to"),
            "attachment": doc.get("attachment"),
            "reactions": doc.get("reactions", {}),
            "delivered": doc.get("delivered", True),
            "seen": doc.get("seen", False)
        }

    @classmethod
    async def get_or_create_conversation(cls, user1: str, user2: str):
        db = get_database()
        conv_id = generate_conversation_id(user1, user2)
        conv = await db.conversations.find_one({"conversation_id": conv_id})
        
        if not conv:
            u1, u2 = sorted([user1.strip().lower(), user2.strip().lower()])
            new_conv = {
                "conversation_id": conv_id,
                "participants": [u1, u2],
                "last_message": "",
                "last_message_sender": "",
                "last_message_timestamp": datetime.now(timezone.utc).isoformat(),
                "unread_counts": {u1: 0, u2: 0},
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            await db.conversations.insert_one(new_conv)
            conv = await db.conversations.find_one({"conversation_id": conv_id})
            
        return conv

    @classmethod
    async def save_message(
        cls,
        sender: str,
        receiver: str,
        content: str,
        reply_to_id: Optional[str] = None,
        attachment: Optional[dict] = None
    ) -> dict:
        db = get_database()
        sender_clean = sender.strip().lower()
        receiver_clean = receiver.strip().lower()

        # Check receiver exists
        rec_user = await db.users.find_one({"username": receiver_clean})
        if not rec_user:
            raise HTTPException(status_code=404, detail=f"Recipient user '{receiver}' does not exist")

        conv_id = generate_conversation_id(sender_clean, receiver_clean)
        await cls.get_or_create_conversation(sender_clean, receiver_clean)

        reply_to_data = None
        if reply_to_id:
            try:
                reply_doc = await db.messages.find_one({"_id": ObjectId(reply_to_id)})
                if reply_doc:
                    reply_to_data = {
                        "id": str(reply_doc["_id"]),
                        "sender": reply_doc["sender"],
                        "content": reply_doc["content"][:60]
                    }
            except Exception:
                pass

        now_str = datetime.now(timezone.utc).isoformat()
        msg_obj = MessageInDB(
            conversation_id=conv_id,
            sender=sender_clean,
            receiver=receiver_clean,
            content=content,
            timestamp=now_str,
            reply_to=reply_to_data,
            attachment=attachment,
            delivered=True,
            seen=False
        )

        res = await db.messages.insert_one(msg_obj.model_dump())
        msg_doc = await db.messages.find_one({"_id": res.inserted_id})

        # Summary snippet for conversation list
        summary_text = content
        if attachment:
            summary_text = f"📎 [{attachment.get('file_type', 'File').capitalize()}] {attachment.get('original_name', 'Attachment')}"

        # Update conversation metadata & unread counter for receiver
        await db.conversations.update_one(
            {"conversation_id": conv_id},
            {
                "$set": {
                    "last_message": summary_text,
                    "last_message_sender": sender_clean,
                    "last_message_timestamp": now_str
                },
                "$inc": {
                    f"unread_counts.{receiver_clean}": 1
                }
            }
        )

        return cls._format_message(msg_doc)

    @classmethod
    async def get_user_conversations(cls, username: str) -> List[dict]:
        db = get_database()
        clean_user = username.strip().lower()

        # Query all conversations where clean_user is a participant
        cursor = db.conversations.find({
            "$or": [
                {"participants": clean_user},
                {"conversation_id": {"$regex": f"(^{clean_user}_|_{clean_user}$)", "$options": "i"}}
            ]
        }).sort("last_message_timestamp", -1)

        results = []
        seen_conv_ids = set()

        async for conv in cursor:
            conv_id = conv.get("conversation_id")
            if not conv_id or conv_id in seen_conv_ids:
                continue
            seen_conv_ids.add(conv_id)

            parts = conv_id.split("_", 1)
            if len(parts) != 2:
                continue

            p1, p2 = parts[0].strip().lower(), parts[1].strip().lower()
            if p1 == clean_user:
                target_username = p2
            elif p2 == clean_user:
                target_username = p1
            else:
                continue

            if not target_username or target_username == clean_user:
                continue

            other_user_doc = await db.users.find_one({"username": target_username})
            other_user_info = {
                "username": target_username,
                "profile_pic": "/static/images/default-avatar.svg",
                "bio": "",
                "status": "Offline",
                "is_online": False,
                "last_seen": ""
            }
            if other_user_doc:
                formatted = AuthService._format_user_response(other_user_doc)
                other_user_info = formatted.model_dump()

            unread = conv.get("unread_counts", {}).get(clean_user, 0)

            # Fetch actual latest message from DB to reflect edits/deletions accurately
            latest_msg = await db.messages.find_one(
                {"conversation_id": conv_id},
                sort=[("timestamp", -1)]
            )
            last_text = conv.get("last_message", "")
            last_sender = conv.get("last_message_sender", "")
            last_ts = conv.get("last_message_timestamp", "")

            if latest_msg:
                if latest_msg.get("is_deleted"):
                    last_text = "🚫 *This message was deleted*"
                elif latest_msg.get("attachment"):
                    att = latest_msg["attachment"]
                    last_text = f"📎 [{att.get('file_type', 'File').capitalize()}] {att.get('original_name', 'Attachment')}"
                else:
                    last_text = latest_msg.get("content", "")
                last_sender = latest_msg.get("sender", "")
                last_ts = latest_msg.get("timestamp", "")

            results.append({
                "conversation_id": conv_id,
                "other_user": other_user_info,
                "last_message": last_text,
                "last_message_sender": last_sender,
                "last_message_timestamp": last_ts,
                "unread_count": unread
            })

        return results

    @classmethod
    async def get_message_history(cls, conversation_id: str, current_user: str, limit: int = 100) -> List[dict]:
        db = get_database()
        # Verify user is participant in conversation
        conv = await db.conversations.find_one({"conversation_id": conversation_id})
        if not conv or current_user.strip().lower() not in conv.get("participants", []):
            raise HTTPException(status_code=403, detail="Access denied to conversation history")

        cursor = db.messages.find({"conversation_id": conversation_id}).sort("timestamp", 1).limit(limit)
        messages = []
        async for doc in cursor:
            messages.append(cls._format_message(doc))
        return messages

    @classmethod
    async def mark_messages_as_seen(cls, conversation_id: str, current_user: str):
        db = get_database()
        clean_user = current_user.strip().lower()
        
        await db.messages.update_many(
            {"conversation_id": conversation_id, "receiver": clean_user, "seen": False},
            {"$set": {"seen": True}}
        )
        
        await db.conversations.update_one(
            {"conversation_id": conversation_id},
            {"$set": {f"unread_counts.{clean_user}": 0}}
        )
        return {"status": "success", "conversation_id": conversation_id}

    @classmethod
    async def edit_message(cls, message_id: str, sender: str, new_content: str):
        db = get_database()
        clean_sender = sender.strip().lower()
        
        try:
            msg_obj_id = ObjectId(message_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid message ID format")

        msg = await db.messages.find_one({"_id": msg_obj_id})
        if not msg:
            raise HTTPException(status_code=404, detail="Message not found")
        if msg["sender"] != clean_sender:
            raise HTTPException(status_code=403, detail="You can only edit your own messages")

        await db.messages.update_one(
            {"_id": msg_obj_id},
            {"$set": {"content": new_content, "is_edited": True}}
        )

        conv_id = msg.get("conversation_id")
        if conv_id:
            await db.conversations.update_one(
                {"conversation_id": conv_id},
                {"$set": {"last_message": new_content}}
            )

        updated_doc = await db.messages.find_one({"_id": msg_obj_id})
        return cls._format_message(updated_doc)

    @classmethod
    async def delete_message(cls, message_id: str, sender: str):
        db = get_database()
        clean_sender = sender.strip().lower()
        
        try:
            msg_obj_id = ObjectId(message_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid message ID format")

        msg = await db.messages.find_one({"_id": msg_obj_id})
        if not msg:
            raise HTTPException(status_code=404, detail="Message not found")
        if msg["sender"] != clean_sender:
            raise HTTPException(status_code=403, detail="You can only delete your own messages")

        deleted_text = "🚫 *This message was deleted*"
        await db.messages.update_one(
            {"_id": msg_obj_id},
            {"$set": {"content": deleted_text, "is_deleted": True, "attachment": None}}
        )

        conv_id = msg.get("conversation_id")
        if conv_id:
            await db.conversations.update_one(
                {"conversation_id": conv_id},
                {"$set": {"last_message": deleted_text}}
            )

        updated_doc = await db.messages.find_one({"_id": msg_obj_id})
        return cls._format_message(updated_doc)

    @classmethod
    async def add_reaction(cls, message_id: str, username: str, emoji: str):
        db = get_database()
        clean_user = username.strip().lower()
        
        try:
            msg_obj_id = ObjectId(message_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid message ID format")

        msg = await db.messages.find_one({"_id": msg_obj_id})
        if not msg:
            raise HTTPException(status_code=404, detail="Message not found")

        reactions = msg.get("reactions", {})
        if emoji in reactions:
            if clean_user in reactions[emoji]:
                reactions[emoji].remove(clean_user)
                if not reactions[emoji]:
                    del reactions[emoji]
            else:
                reactions[emoji].append(clean_user)
        else:
            reactions[emoji] = [clean_user]

        await db.messages.update_one(
            {"_id": msg_obj_id},
            {"$set": {"reactions": reactions}}
        )
        updated_doc = await db.messages.find_one({"_id": msg_obj_id})
        return cls._format_message(updated_doc)
