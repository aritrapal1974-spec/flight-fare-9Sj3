from datetime import datetime
from typing import Any
from scrapers.adapters.base_adapter import BaseSourceAdapter
from scrapers.ignav.scraper import IgnavScraper


class IgnavSourceAdapter(BaseSourceAdapter):
    """
    Live Integration Adapter for Ignav Global Fare API.
    Provides real-time quotes across all domestic Indian routes.
    """

    def __init__(self):
        super().__init__(
            name="Ignav",
            source_type="AGGREGATOR",
            status="ACTIVE_LIVE",
            compliance_notes="Authorized REST API token integration (IGNAV_API_KEY in .env). Fully compliant with rate-limits and ToS."
        )
        self.client = IgnavScraper()

    def search(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:
        flights = self.client.search(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )
        self.last_collection_timestamp = datetime.utcnow().isoformat()
        self.total_quotes_collected += len(flights)
        return flights
