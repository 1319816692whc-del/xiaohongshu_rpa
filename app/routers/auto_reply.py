from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.config import get_config
from app.schemas import AutoReplyConfigUpdate, AntiRiskConfigUpdate

router = APIRouter(prefix="/api/v1/auto-reply", tags=["auto_reply"])


@router.get("/config")
def get_auto_reply_config(user: dict = Depends(get_current_user)):
    cfg = get_config()
    return {
        "data": {
            "auto_reply": cfg.auto_reply.model_dump(),
            "anti_risk": cfg.anti_risk.model_dump(),
        }
    }


@router.put("/config")
def update_auto_reply_config(req: AutoReplyConfigUpdate, user: dict = Depends(get_current_user)):
    cfg = get_config()
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(cfg.auto_reply, k, v)
    return {"message": "已更新", "data": cfg.auto_reply.model_dump()}


@router.put("/anti-risk")
def update_anti_risk_config(req: AntiRiskConfigUpdate, user: dict = Depends(get_current_user)):
    cfg = get_config()
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(cfg.anti_risk, k, v)
    return {"message": "已更新", "data": cfg.anti_risk.model_dump()}


@router.get("/status")
def get_auto_reply_status(user: dict = Depends(get_current_user)):
    cfg = get_config()
    return {
        "data": {
            "enabled": cfg.auto_reply.enabled,
            "collector_running": False,
            "queue_size": 0,
        }
    }
