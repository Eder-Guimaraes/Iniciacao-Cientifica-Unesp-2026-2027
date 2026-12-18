from pydantic import BaseModel, Field

class ReadingRequest(BaseModel):
    setpoint: float = Field(gt=-1, lt=51)
    control_signal: float
    temperature: float = Field(gt=-1, lt=101)

