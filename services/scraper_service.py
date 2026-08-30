from typing import Any

from sqlalchemy.orm import Session

from database.crud import create_flights
from scrapers.registry import create_orchestrator


class ScraperService:

    def __init__(self):
        self.orchestrator = create_orchestrator()

    # ==================================================
    # SEARCH + SAVE ALL SOURCES
    # ==================================================

    def search_flights(
        self,
        db: Session,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:

        flights = self.orchestrator.search_all(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )

        # Save results to database
        if flights:
            create_flights(
                db,
                flights
            )

        return flights

    # ==================================================
    # SEARCH ONE SOURCE + SAVE
    # ==================================================

    def search_source(
        self,
        db: Session,
        source: str,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:

        flights = self.orchestrator.search_source(
            source_name=source,
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )

        if flights:
            create_flights(
                db,
                flights
            )

        return flights

    # ==================================================
    # AVAILABLE SOURCES
    # ==================================================

    def get_sources(self) -> list[str]:

        return self.orchestrator.available_sources()