from typing import Literal, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.database import get_db
from database.crud import get_flights
from services.flight_ranking_service import FlightRankingService


router = APIRouter()


INDIAN_AIRPORTS = [
    {"code": "DEL", "city": "Delhi", "name": "Indira Gandhi International Airport (DEL)"},
    {"code": "BOM", "city": "Mumbai", "name": "Chhatrapati Shivaji Maharaj International Airport (BOM)"},
    {"code": "BLR", "city": "Bengaluru", "name": "Kempegowda International Airport (BLR)"},
    {"code": "CCU", "city": "Kolkata", "name": "Netaji Subhash Chandra Bose International Airport (CCU)"},
    {"code": "HYD", "city": "Hyderabad", "name": "Rajiv Gandhi International Airport (HYD)"},
    {"code": "MAA", "city": "Chennai", "name": "Chennai International Airport (MAA)"},
    {"code": "PNQ", "city": "Pune", "name": "Pune Airport (PNQ)"},
    {"code": "GOI", "city": "Goa", "name": "Dabolim / Manohar International Airport (GOI)"},
    {"code": "AMD", "city": "Ahmedabad", "name": "Sardar Vallabhbhai Patel International Airport (AMD)"},
    {"code": "COK", "city": "Kochi", "name": "Cochin International Airport (COK)"},
]


@router.get("/airports")
def get_airports():
    """
    Get major Indian airports for GARUDA search autocomplete.
    """
    return {
        "success": True,
        "airports": INDIAN_AIRPORTS
    }


@router.get("/search")
def search_flights(
    origin: str = Query("DEL", min_length=3, max_length=5),
    destination: str = Query("BOM", min_length=3, max_length=5),
    departure_date: Optional[str] = Query(None),
    max_stops: Optional[int] = Query(None, ge=0, le=2),
    airline: Optional[str] = Query(None),
    max_price: Optional[float] = Query(None, ge=0),
    sort: Literal["best", "cheapest", "fastest"] = Query("best"),
    db: Session = Depends(get_db)
):
    """
    GARUDA Flight Search Endpoint.
    Returns categorized flight options: Best (GARUDA Utility), Cheapest, and Fastest.
    """
    results = FlightRankingService.search_flights(
        db=db,
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        max_stops=max_stops,
        airline=airline,
        max_price=max_price,
        sort_by=sort
    )
    return {
        "success": True,
        **results
    }


@router.get("/")
def list_flights(
    origin: Optional[str] = Query(None),
    destination: Optional[str] = Query(None),
    departure_date: Optional[str] = Query(None),
    max_price_inr: Optional[float] = Query(None, ge=0),
    max_stops: Optional[int] = Query(None, ge=0, le=2),
    sort: str = Query("price_inr_asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Paginated list of saved flight records.
    """
    flights, meta = get_flights(
        db=db,
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        max_price_inr=max_price_inr,
        max_stops=max_stops,
        sort=sort,
        page=page,
        limit=limit
    )
    return {
        "success": True,
        "count": len(flights),
        "page": meta["page"],
        "limit": meta["limit"],
        "total": meta["total"],
        "total_pages": meta["total_pages"],
        "flights": [
            {
                "id": f.id,
                "airline": f.airline,
                "flight_number": f.flight_number,
                "origin": f.origin,
                "destination": f.destination,
                "departure_date": f.departure_date,
                "departure_time": f.departure_time,
                "arrival_time": f.arrival_time,
                "duration": f.duration,
                "stops": f.stops,
                "price": f.price,
                "currency": f.currency,
                "price_inr": f.price_inr,
                "exchange_rate": f.exchange_rate,
                "source": f.source,
                "scraped_at": f.scraped_at.isoformat() if f.scraped_at else None,
            }
            for f in flights
        ]
    }