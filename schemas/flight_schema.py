from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FlightBase(BaseModel):
    airline: str
    flight_number: Optional[str] = None
    origin: str
    destination: str
    departure_date: Optional[str] = None
    departure_time: Optional[str] = None
    arrival_time: Optional[str] = None
    duration: Optional[str] = None
    stops: int = 0
    price: float
    currency: str = "INR"
    price_inr: Optional[float] = None
    exchange_rate: Optional[float] = None
    source: str = "Ignav"


class FlightCreate(FlightBase):
    pass


class FlightResponse(FlightBase):
    id: int
    scraped_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FlightSearchRequest(BaseModel):
    origin: str = Field(..., min_length=3, max_length=3)
    destination: str = Field(..., min_length=3, max_length=3)
    departure_date: str
    return_date: Optional[str] = None
    passengers: int = Field(default=1, ge=1, le=9)


class ProviderStatus(BaseModel):
    source: str
    success: bool
    flights: int = 0
    error: Optional[str] = None


class FlightListResponse(BaseModel):
    success: bool = True
    count: int
    page: int
    limit: int
    total: int
    total_pages: int
    flights: list[FlightResponse]


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None