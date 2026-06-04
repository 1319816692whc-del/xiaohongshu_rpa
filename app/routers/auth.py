from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Device
from app.auth import create_token, verify_password, get_current_user
from app.schemas import LoginRequest
from app.config import get_config
from app.models import OperationLog
from app.models import _now

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    cfg = get_config()
    if req.username != cfg.admin.username or req.password != cfg.admin.password:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_token(1, cfg.admin.username, "admin")
    return {"token": token, "user": {"id": 1, "username": cfg.admin.username, "role": "admin"}}


@router.get("/profile")
def get_profile(user: dict = Depends(get_current_user)):
    return {"data": user}
