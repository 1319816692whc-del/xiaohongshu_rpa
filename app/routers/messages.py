from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Message, _now
from app.auth import get_current_user

router = APIRouter(prefix="/api/v1/messages", tags=["messages"])


@router.post("/{msg_id}/confirm")
def confirm_message(msg_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    msg = db.query(Message).filter(Message.id == msg_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="消息不存在")
    msg.status = "confirmed"
    msg.sent_at = _now()
    db.commit()
    return {"message": "已确认发送"}


@router.post("/{msg_id}/retry")
def retry_message(msg_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    msg = db.query(Message).filter(Message.id == msg_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="消息不存在")
    msg.status = "pending"
    db.commit()
    return {"message": "已重新加入发送队列"}
