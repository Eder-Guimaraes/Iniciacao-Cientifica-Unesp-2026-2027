from typing import Literal

from pydantic import BaseModel


class AlertRequest(BaseModel):
    level: Literal[
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL"
    ]

    code: str
    description: str