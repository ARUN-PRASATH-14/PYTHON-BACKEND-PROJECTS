from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from app.auth.jwt import get_current_user
from app.services.chat_service import ChatService
from app.models.message import MessageSendRequest, MessageEditRequest, MessageReactionRequest

router = APIRouter(prefix="/api/chat", tags=["Chat"])

@router.get("/conversations")
async def get_conversations(current_user: dict = Depends(get_current_user)):
    return await ChatService.get_user_conversations(current_user["username"])

@router.get("/messages/{conversation_id}")
async def get_messages(
    conversation_id: str,
    limit: int = Query(100, ge=1, le=500),
    current_user: dict = Depends(get_current_user)
):
    return await ChatService.get_message_history(conversation_id, current_user["username"], limit=limit)

@router.post("/messages/send")
async def send_message(
    req: MessageSendRequest,
    current_user: dict = Depends(get_current_user)
):
    attachment_dict = req.attachment.model_dump() if req.attachment else None
    return await ChatService.save_message(
        sender=current_user["username"],
        receiver=req.receiver,
        content=req.content,
        reply_to_id=req.reply_to_id,
        attachment=attachment_dict
    )

@router.post("/messages/{conversation_id}/seen")
async def mark_seen(
    conversation_id: str,
    current_user: dict = Depends(get_current_user)
):
    return await ChatService.mark_messages_as_seen(conversation_id, current_user["username"])

@router.put("/messages/{message_id}")
async def edit_message(
    message_id: str,
    req: MessageEditRequest,
    current_user: dict = Depends(get_current_user)
):
    return await ChatService.edit_message(message_id, current_user["username"], req.content)

@router.delete("/messages/{message_id}")
async def delete_message(
    message_id: str,
    current_user: dict = Depends(get_current_user)
):
    return await ChatService.delete_message(message_id, current_user["username"])

@router.post("/messages/{message_id}/react")
async def react_to_message(
    message_id: str,
    req: MessageReactionRequest,
    current_user: dict = Depends(get_current_user)
):
    return await ChatService.add_reaction(message_id, current_user["username"], req.emoji)
