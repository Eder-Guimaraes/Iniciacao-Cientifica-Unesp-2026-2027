from typing import Literal

from pydantic import BaseModel, Field


class StatusRequest(BaseModel):
    state: Literal[0, 1] = Field(strict=True)