from typing import Literal

from pydantic import BaseModel


class MessageRequest(BaseModel):
    type: Literal[
        "reading",
        "status",
        "event"
    ]

    data: dict