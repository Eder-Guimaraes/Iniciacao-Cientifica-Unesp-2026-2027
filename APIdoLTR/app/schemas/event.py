from pydantic import BaseModel, ConfigDict
from datetime import datetime


class EventRequest(BaseModel):
    event: str
    description: str

class EventResponse(BaseModel):
    id: int
    event: str
    description: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)