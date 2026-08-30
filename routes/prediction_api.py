from typing import Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Query

from services.ml_prediction_service import MLPredictionService


router = APIRouter()


class FarePredictionRequest(BaseModel):
    origin: str = Field(..., min_length=3, max_length=5, json_schema_extra={"example": "DEL"})
    destination: str = Field(..., min_length=3, max_length=5, json_schema_extra={"example": "BOM"})
    departure_date: str = Field(..., json_schema_extra={"example": "2026-09-05"})
    airline: Optional[str] = Field("IndiGo", json_schema_extra={"example": "IndiGo"})
    stops: Optional[int] = Field(0, ge=0, le=3)
    departure_time: Optional[str] = Field("08:00", json_schema_extra={"example": "08:00"})


@router.post("/fare")
def predict_fare(req: FarePredictionRequest):
    """
    ML Fare Prediction for any route with XAI feature contributions.
    """
    result = MLPredictionService.predict_fare(
        origin=req.origin,
        destination=req.destination,
        departure_date=req.departure_date,
        airline=req.airline or "IndiGo",
        stops=req.stops or 0,
        departure_time=req.departure_time or "08:00"
    )
    return {
        "success": True,
        "prediction": result
    }


@router.get("/buy-vs-wait")
def get_buy_vs_wait(
    origin: str = Query(..., min_length=3, max_length=5),
    destination: str = Query(..., min_length=3, max_length=5),
    departure_date: str = Query(...),
    current_price: Optional[float] = Query(None, ge=0)
):
    """
    AI Buy Now vs Wait Recommendation with drop/surge probabilities and 7-day projected curve.
    """
    rec = MLPredictionService.get_buy_vs_wait_recommendation(
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        current_price=current_price
    )
    return {
        "success": True,
        "origin": origin.upper(),
        "destination": destination.upper(),
        "departure_date": departure_date,
        "recommendation": rec
    }


@router.get("/forecast-30d")
def get_30d_forecast(
    origin: str = Query(..., min_length=3, max_length=5),
    destination: str = Query(..., min_length=3, max_length=5)
):
    """
    30-day daily lowest fare forecast calendar.
    """
    forecast = MLPredictionService.get_30d_forecast(origin=origin, destination=destination)
    return {
        "success": True,
        "origin": origin.upper(),
        "destination": destination.upper(),
        "count": len(forecast),
        "forecast": forecast
    }
