import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from app.auth.jwt import decode_access_token
from app.websocket.manager import manager
from app.services.chat_service import ChatService

logger = logging.getLogger("nammachat.websocket_handlers")
router = APIRouter(tags=["WebSockets"])

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    username = payload["sub"].strip().lower()
    await manager.connect(username, websocket)

    try:
        while True:
            raw_data = await websocket.receive_text()
            try:
                data = json.loads(raw_data)
            except Exception:
                continue

            event_type = data.get("event")

            if event_type == "send_message":
                recipient = data.get("recipient", "").strip().lower()
                content = data.get("content", "").strip()
                reply_to_id = data.get("reply_to_id")
                attachment = data.get("attachment")

                if recipient and (content or attachment):
                    # Save message to Mongo Atlas
                    msg_dict = await ChatService.save_message(
                        sender=username,
                        receiver=recipient,
                        content=content,
                        reply_to_id=reply_to_id,
                        attachment=attachment
                    )

                    # Deliver to recipient if connected
                    recipient_payload = {
                        "event": "receive_message",
                        "message": msg_dict
                    }
                    delivered = await manager.send_personal_json(recipient_payload, recipient)

                    # Debug Print Statements
                    logger.info("========================================")
                    logger.info(f"Logged-in User      : {username}")
                    logger.info(f"Selected Chat       : {recipient}")
                    logger.info(f"Sender              : {msg_dict['sender']}")
                    logger.info(f"Receiver            : {msg_dict['receiver']}")
                    logger.info(f"Conversation ID     : {msg_dict['conversation_id']}")
                    logger.info(f"Connected WebSockets: {list(manager.active_connections.keys())}")
                    logger.info(f"Message Delivery    : {'SUCCESS (Live WS to ' + recipient + ')' if delivered else 'SAVED TO DB (Recipient Offline)'}")
                    logger.info("========================================")

                    # Send acknowledgement back to sender
                    sender_payload = {
                        "event": "message_sent_ack",
                        "message": msg_dict,
                        "recipient_online": delivered
                    }
                    await websocket.send_json(sender_payload)

            elif event_type == "typing":
                recipient = data.get("recipient", "").strip().lower()
                if recipient:
                    await manager.send_personal_json({
                        "event": "typing",
                        "sender": username
                    }, recipient)

            elif event_type == "stop_typing":
                recipient = data.get("recipient", "").strip().lower()
                if recipient:
                    await manager.send_personal_json({
                        "event": "stop_typing",
                        "sender": username
                    }, recipient)

            elif event_type == "message_seen":
                conversation_id = data.get("conversation_id")
                recipient = data.get("recipient", "").strip().lower()
                if conversation_id:
                    await ChatService.mark_messages_as_seen(conversation_id, username)
                    if recipient:
                        await manager.send_personal_json({
                            "event": "message_seen",
                            "conversation_id": conversation_id,
                            "seen_by": username
                        }, recipient)

    except WebSocketDisconnect:
        await manager.disconnect(username, websocket)
    except Exception as e:
        logger.error(f"WebSocket error for user {username}: {e}")
        await manager.disconnect(username, websocket)
