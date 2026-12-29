from typing import Literal

from pydantic import BaseModel


class MessageRequest(BaseModel):
    type: Literal[
        "reading",
        "event",
        "heartbeat"
    ]

    data: dict