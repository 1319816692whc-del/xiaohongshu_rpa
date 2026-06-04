from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Device, _now
from app.schemas import DeviceCreate, DeviceUpdate
from app.auth import get_current_user

router = APIRouter(prefix="/api/v1/devices", tags=["devices"])


@router.get("")
def list_devices(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    devices = db.query(Device).order_by(Device.id).all()
    return {"data": [d.__dict__ for d in devices]}


@router.get("/{device_id}")
def get_device(device_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    return {"data": device}


@router.post("")
def create_device(req: DeviceCreate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    if db.query(Device).filter(Device.phone_ip == req.phone_ip).first():
        raise HTTPException(status_code=400, detail="该 IP 已存在")
    device = Device(**req.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return {"data": device}


@router.put("/{device_id}")
def update_device(device_id: int, req: DeviceUpdate, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(device, k, v)
    device.updated_at = _now()
    db.commit()
    db.refresh(device)
    return {"data": device}


@router.delete("/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    db.delete(device)
    db.commit()
    return {"message": "设备已删除"}


@router.post("/{device_id}/test")
def test_device(device_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    try:
        import subprocess
        result = subprocess.run(
            ["adb", "connect", f"{device.phone_ip}:{device.adb_port}"],
            capture_output=True, text=True, timeout=10
        )
        connected = "connected" in result.stdout.lower() or "already" in result.stdout.lower()
        return {"data": {"connected": connected, "message": result.stdout.strip()}}
    except Exception as e:
        return {"data": {"connected": False, "message": str(e)}}


@router.post("/{device_id}/scan")
def trigger_scan(device_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    return {"message": f"已触发设备 {device.name} 的采集任务"}
