from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class ReadingRequest(BaseModel):
    device_id: str
    setpoint: float = Field(gt=-1, lt=51)
    control_signal: float
    temperature: float = Field(gt=-1, lt=101)

class ReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timestamp: datetime
    setpoint: float
    control_signal: float
    temperature: float