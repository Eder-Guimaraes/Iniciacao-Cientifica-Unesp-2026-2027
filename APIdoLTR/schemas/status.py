from typing import Literal

from pydantic import BaseModel, Field


class StatusRequest(BaseModel):
    state: Literal[
        "HEALTHY",
        "DEGRADED",
        "UNHEALTHY",
        "OFFLINE"
    ]

    summary: str = Field(gt=5, lt=150)