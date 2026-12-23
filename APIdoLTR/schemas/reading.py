from pydantic import BaseModel, Field
from datetime import datetime

class ReadingRequest(BaseModel):
    setpoint: float = Field(gt=-1, lt=51)
    control_signal: float
    temperature: float = Field(gt=-1, lt=101)

class ReadingResponse(BaseModel):
    id: int
    timestamp: datetime
    setpoint: float
    control_signal: float
    temperature: float