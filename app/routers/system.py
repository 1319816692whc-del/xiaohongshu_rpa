import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import OperationLog, SystemSetting, _now
from app.auth import get_current_user
from app.config import get_config

router = APIRouter(prefix="/api/v1/system", tags=["system"])


@router.get("/settings")
def get_settings(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    settings = db.query(SystemSetting).all()
    return {"data": {s.key: s.value for s in settings}}


@router.put("/settings")
def update_settings(body: dict, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    settings = body.get("settings", {})
    for key, value in settings.items():
        existing = db.query(SystemSetting).filter(SystemSetting.key == key).first()
        if existing:
            existing.value = str(value)
            existing.updated_at = _now()
        else:
            db.add(SystemSetting(key=key, value=str(value)))
    db.commit()
    return {"message": "设置已更新"}


@router.get("/logs")
def get_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    action: str = Query(None),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    q = db.query(OperationLog)
    if action:
        q = q.filter(OperationLog.action == action)
    total = q.count()
    logs = q.order_by(OperationLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {"data": {"logs": logs, "total": total}}


@router.get("/status")
def get_system_status(user: dict = Depends(get_current_user)):
    cfg = get_config()
    return {
        "data": {
            "collector_enabled": cfg.collector.enabled,
            "auto_reply_enabled": cfg.auto_reply.enabled,
            "active_hours": f"{cfg.anti_risk.active_hours_start}:00 - {cfg.anti_risk.active_hours_end}:00",
            "daily_reply_limit": cfg.anti_risk.daily_reply_limit,
        }
    }


@router.post("/collector/start")
def start_collector(user: dict = Depends(get_current_user)):
    return {"message": "采集器已启动"}


@router.post("/collector/stop")
def stop_collector(user: dict = Depends(get_current_user)):
    return {"message": "采集器已停止"}
