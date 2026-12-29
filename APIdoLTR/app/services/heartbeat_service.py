from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.event import Event


def registrar_heartbeat(db: Session, device_id: str, uptime_ms: int):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        return None

    if device.uptime_ms is not None and uptime_ms < device.uptime_ms:
        db.add(
            Event(
                event="device_reboot",
                description=(
                    f"Arduino reiniciou (uptime foi de "
                    f"{device.uptime_ms}ms para {uptime_ms}ms)."
                ),
            )
        )

    device.last_seen_at = datetime.now(timezone.utc)
    device.uptime_ms = uptime_ms
    db.commit()
    db.refresh(device)
    return device


def consultar_dispositivo(db: Session, device_id: str):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        return None

    last_seen = device.last_seen_at
    if last_seen is None:
        online = False
        segundos_sem_sinal = None
    else:
        if last_seen.tzinfo is None:
            last_seen = last_seen.replace(tzinfo=timezone.utc)
        atraso = (datetime.now(timezone.utc) - last_seen).total_seconds()
        online = atraso <= device.timeout_seconds
        segundos_sem_sinal = round(max(atraso, 0.0), 1)

    return {
        "device_id": device.id,
        "name": device.name,
        "location": device.location,
        "online": online,
        "segundos_sem_sinal": segundos_sem_sinal,
        "uptime_ms": device.uptime_ms,
        "last_seen_at": last_seen,
    }
