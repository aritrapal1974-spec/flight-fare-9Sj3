from typing import Any

from scrapers.base_scraper import BaseScraper
from scrapers.normalizer import FlightNormalizer


class ScraperOrchestrator:

    def __init__(self):
        self.scrapers: dict[str, BaseScraper] = {}

    # --------------------------------------------------
    # REGISTER
    # --------------------------------------------------

    def register(self, scraper: BaseScraper) -> None:

        name = scraper.source_name.lower()

        self.scrapers[name] = scraper

        print(
            f"[ORCHESTRATOR] Registered: {scraper.source_name}"
        )

    # --------------------------------------------------
    # UNREGISTER
    # --------------------------------------------------

    def unregister(self, source_name: str) -> None:

        self.scrapers.pop(
            source_name.lower(),
            None
        )

    # --------------------------------------------------
    # SOURCES
    # --------------------------------------------------

    def available_sources(self) -> list[str]:

        return list(self.scrapers.keys())

    # --------------------------------------------------
    # SEARCH ONE SOURCE
    # --------------------------------------------------

    def search_source(
        self,
        source_name: str,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:

        source = source_name.lower()

        scraper = self.scrapers.get(source)

        if scraper is None:

            raise ValueError(
                f"Scraper '{source_name}' is not registered"
            )

        flights = scraper.search(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )

        return [
            FlightNormalizer.normalize(flight)
            for flight in flights
        ]

    # --------------------------------------------------
    # SEARCH ALL SOURCES
    # --------------------------------------------------

    def search_all(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:

        all_flights = []

        for source_name, scraper in self.scrapers.items():

            print(
                f"[ORCHESTRATOR] Searching {source_name}..."
            )

            try:

                flights = scraper.search(
                    origin=origin,
                    destination=destination,
                    departure_date=departure_date,
                    return_date=return_date,
                    passengers=passengers
                )

                normalized = [
                    FlightNormalizer.normalize(flight)
                    for flight in flights
                ]

                all_flights.extend(normalized)

                print(
                    f"[ORCHESTRATOR] "
                    f"{source_name}: "
                    f"{len(normalized)} flights"
                )

            except Exception as e:

                print(
                    f"[ORCHESTRATOR] "
                    f"{source_name} failed: {e}"
                )

                # Continue with other sources.
                continue

        return self.sort_by_price(all_flights)

    # --------------------------------------------------
    # SORT
    # --------------------------------------------------

    @staticmethod
    def sort_by_price(
        flights: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:

        return sorted(
            flights,
            key=lambda flight: (
                flight.get("price")
                if flight.get("price") is not None
                else float("inf")
            )
        ) 