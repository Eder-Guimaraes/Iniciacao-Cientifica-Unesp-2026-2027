from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.schemas.heartbeat import DeviceResponse
from app.services.heartbeat_service import consultar_dispositivo

router = APIRouter(prefix="/devices", tags=["devices"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{device_id}", response_model=DeviceResponse)
def obter_dispositivo(device_id: str, db: Session = Depends(get_db)):
    dados = consultar_dispositivo(db, device_id)
    if not dados:
        raise HTTPException(status_code=404, detail="Dispositivo não encontrado.")
    return dados
