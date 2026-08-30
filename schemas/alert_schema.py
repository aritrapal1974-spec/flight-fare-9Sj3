from pydantic import BaseModel
from typing import Optional


class AlertCreate(BaseModel):

    origin: str

    destination: str

    target_price: float

    email: str


class AlertResponse(AlertCreate):

    id: int

    active: bool

    class Config:
        from_attributes = True