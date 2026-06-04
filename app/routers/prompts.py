from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import PromptTemplate, _now
from app.schemas import PromptTemplateCreate, PromptTemplateUpdate
from app.auth import get_current_user

router = APIRouter(prefix="/api/v1/prompts", tags=["prompts"])


@router.get("")
def list_prompts(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    prompts = db.query(PromptTemplate).order_by(PromptTemplate.id).all()
    return {"data": prompts}


@router.post("")
def create_prompt(req: PromptTemplateCreate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    if req.is_default:
        db.query(PromptTemplate).filter(PromptTemplate.is_default == True).update({"is_default": False})
    prompt = PromptTemplate(**req.model_dump())
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return {"data": prompt}


@router.put("/{prompt_id}")
def update_prompt(prompt_id: int, req: PromptTemplateUpdate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    prompt = db.query(PromptTemplate).filter(PromptTemplate.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="模板不存在")
    if req.is_default:
        db.query(PromptTemplate).filter(PromptTemplate.is_default == True).update({"is_default": False})
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(prompt, k, v)
    prompt.updated_at = _now()
    db.commit()
    db.refresh(prompt)
    return {"data": prompt}


@router.delete("/{prompt_id}")
def delete_prompt(prompt_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    prompt = db.query(PromptTemplate).filter(PromptTemplate.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="模板不存在")
    db.delete(prompt)
    db.commit()
    return {"message": "已删除"}


@router.post("/{prompt_id}/preview")
def preview_prompt(prompt_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    prompt = db.query(PromptTemplate).filter(PromptTemplate.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="模板不存在")
    return {"data": {"system_prompt": prompt.system_prompt, "context_count": prompt.context_messages_count}}
