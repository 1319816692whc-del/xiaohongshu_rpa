from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import LLMProvider, _now
from app.schemas import LLMProviderCreate, LLMProviderUpdate
from app.auth import get_current_user

router = APIRouter(prefix="/api/v1/llm-providers", tags=["llm_providers"])


@router.get("")
def list_providers(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    providers = db.query(LLMProvider).order_by(LLMProvider.priority).all()
    result = []
    for p in providers:
        d = {c.name: getattr(p, c.name) for c in p.__table__.columns}
        d["api_key"] = d["api_key"][:8] + "***" if len(d.get("api_key", "")) > 8 else "***"
        result.append(d)
    return {"data": result}


@router.post("")
def create_provider(req: LLMProviderCreate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    provider = LLMProvider(**req.model_dump())
    db.add(provider)
    db.commit()
    db.refresh(provider)
    return {"data": {c.name: getattr(provider, c.name) for c in provider.__table__.columns}}


@router.put("/{provider_id}")
def update_provider(provider_id: int, req: LLMProviderUpdate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    provider = db.query(LLMProvider).filter(LLMProvider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="提供商不存在")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(provider, k, v)
    db.commit()
    db.refresh(provider)
    return {"message": "已更新"}


@router.delete("/{provider_id}")
def delete_provider(provider_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    provider = db.query(LLMProvider).filter(LLMProvider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="提供商不存在")
    db.delete(provider)
    db.commit()
    return {"message": "已删除"}


@router.post("/{provider_id}/test")
def test_provider(provider_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    provider = db.query(LLMProvider).filter(LLMProvider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="提供商不存在")
    return {"data": {"connected": True, "message": "连通性测试将在 LLM 服务实现后可用"}}
