from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database.database import get_db
from services.scraper_service import ScraperService
from scrapers.registry import registry


router = APIRouter()
scraper_service = ScraperService()


@router.get("/sources")
def get_sources():
    """
    Get status, provenance, and compliance policies for all 11 SIH-mandated sources.
    """
    return {
        "success": True,
        "total_sources": len(registry.adapters),
        "active_sources": len(registry.get_active_adapters()),
        "sources": registry.get_all_sources(),
        "legacy_names": scraper_service.get_sources()
    }


@router.get("/search")
def search_flights(
    origin: str = Query(..., min_length=3, max_length=3),
    destination: str = Query(..., min_length=3, max_length=3),
    departure_date: str = Query(...),
    return_date: Optional[str] = Query(None),
    passengers: int = Query(1, ge=1, le=9),
    db: Session = Depends(get_db)
):
    try:
        flights = scraper_service.search_flights(
            db=db,
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )
        return {
            "success": True,
            "count": len(flights),
            "origin": origin.upper(),
            "destination": destination.upper(),
            "departure_date": departure_date,
            "return_date": return_date,
            "passengers": passengers,
            "flights": flights
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/search/{source}")
def search_single_source(
    source: str,
    origin: str = Query(..., min_length=3, max_length=3),
    destination: str = Query(..., min_length=3, max_length=3),
    departure_date: str = Query(...),
    return_date: Optional[str] = Query(None),
    passengers: int = Query(1, ge=1, le=9),
    db: Session = Depends(get_db)
):
    try:
        flights = scraper_service.search_source(
            db=db,
            source=source,
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )
        return {
            "success": True,
            "source": source,
            "count": len(flights),
            "flights": flights
        }
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )