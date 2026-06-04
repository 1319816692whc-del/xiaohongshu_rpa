from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Conversation, Message, Device, _now
from app.schemas import ConversationReply
from app.auth import get_current_user

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


@router.get("")
def list_conversations(
    device_id: int = Query(None),
    conversation_type: str = Query(None),
    unread_only: bool = Query(False),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    q = db.query(Conversation)
    if device_id:
        q = q.filter(Conversation.device_id == device_id)
    if conversation_type:
        q = q.filter(Conversation.conversation_type == conversation_type)
    if unread_only:
        q = q.filter(Conversation.unread_count > 0)
    convs = q.order_by(Conversation.last_message_at.desc()).all()
    result = []
    for c in convs:
        d = {
            "id": c.id,
            "device_id": c.device_id,
            "target_user_id": c.target_user_id,
            "target_nickname": c.target_nickname,
            "conversation_type": c.conversation_type,
            "source_id": c.source_id,
            "last_message_at": c.last_message_at,
            "last_message_preview": c.last_message_preview,
            "unread_count": c.unread_count,
            "ai_reply_enabled": c.ai_reply_enabled,
            "created_at": c.created_at,
        }
        device = db.query(Device).filter(Device.id == c.device_id).first()
        d["device_name"] = device.name if device else "未知"
        d["xhs_nickname"] = device.xhs_nickname if device else ""
        result.append(d)
    return {"data": result}


@router.get("/{conv_id}/messages")
def get_messages(
    conv_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="会话不存在")
    total = db.query(Message).filter(Message.conversation_id == conv_id).count()
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    messages.reverse()
    return {"data": {"messages": messages, "total": total, "page": page, "page_size": page_size}}


@router.post("/{conv_id}/reply")
def reply_to_conversation(
    conv_id: int,
    req: ConversationReply,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="会话不存在")

    msg = Message(
        conversation_id=conv_id,
        direction="out",
        content=req.content,
        sender_name="我",
        is_ai_generated=False,
        status="pending",
        created_at=_now(),
    )
    db.add(msg)
    conv.last_message_at = _now()
    conv.last_message_preview = req.content[:100]
    db.commit()
    db.refresh(msg)
    return {"data": msg}


@router.post("/{conv_id}/ai-reply")
def generate_ai_reply(
    conv_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="会话不存在")

    recent_msgs = (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.desc())
        .limit(10)
        .all()
    )
    recent_msgs.reverse()

    return {
        "data": {
            "conversation_id": conv_id,
            "context": [{"direction": m.direction, "content": m.content} for m in recent_msgs],
            "preview": "AI 回复预览功能将在 LLM 服务实现后可用",
        }
    }
