from pydantic import BaseModel


class EventRequest(BaseModel):
    event: str
    description: str