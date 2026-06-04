import asyncio
import logging
from typing import Optional
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Conversation, Message, Device, _now
from app.services.adb_executor import adb_executor

logger = logging.getLogger(__name__)


async def send_reply(conversation_id: int, content: str, is_ai: bool = False, ai_model: str = None) -> bool:
    db = SessionLocal()
    try:
        conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if not conv:
            logger.error(f"会话不存在: {conversation_id}")
            return False

        device = db.query(Device).filter(Device.id == conv.device_id).first()
        if not device:
            logger.error(f"设备不存在: {conv.device_id}")
            return False

        success = await adb_executor.send_message(
            device.phone_ip,
            device.adb_port,
            conv.target_nickname,
            content,
        )

        status = "sent" if success else "failed"
        msg = Message(
            conversation_id=conversation_id,
            direction="out",
            content=content,
            sender_name="我",
            is_ai_generated=is_ai,
            ai_model=ai_model,
            status=status,
            created_at=_now(),
            sent_at=_now() if success else None,
        )
        db.add(msg)

        if success:
            conv.last_message_at = _now()
            conv.last_message_preview = content[:100]

        db.commit()
        return success
    except Exception as e:
        logger.error(f"发送回复失败: {e}")
        return False
    finally:
        db.close()


async def retry_message(message_id: int) -> bool:
    db = SessionLocal()
    try:
        msg = db.query(Message).filter(Message.id == message_id).first()
        if not msg:
            return False

        conv = db.query(Conversation).filter(Conversation.id == msg.conversation_id).first()
        device = db.query(Device).filter(Device.id == conv.device_id).first()

        success = await adb_executor.send_message(
            device.phone_ip,
            device.adb_port,
            conv.target_nickname,
            msg.content,
        )

        msg.status = "sent" if success else "failed"
        if success:
            msg.sent_at = _now()
        db.commit()
        return success
    except Exception as e:
        logger.error(f"重试消息失败: {e}")
        return False
    finally:
        db.close()
