from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class HeartbeatPayload(BaseModel):
    device_id: str
    uptime_ms: int = Field(ge=0)


class DeviceResponse(BaseModel):
    device_id: str
    name: str
    location: Optional[str] = None
    online: bool
    segundos_sem_sinal: Optional[float] = None
    uptime_ms: Optional[int] = None
    last_seen_at: Optional[datetime] = None
