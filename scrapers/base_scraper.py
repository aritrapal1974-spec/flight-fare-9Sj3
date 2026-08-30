from abc import ABC, abstractmethod
from typing import Any


class BaseScraper(ABC):

    def __init__(self, source_name: str):
        self.source_name = source_name

    # ==================================================
    # SEARCH
    # ==================================================

    @abstractmethod
    def search(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:
        """
        Search for flights from the source.
        """
        pass

    # ==================================================
    # FETCH
    # ==================================================

    @abstractmethod
    def fetch(
        self,
        url: str,
        payload: dict | None = None
    ) -> Any:
        """
        Fetch raw data from the source.
        """
        pass

    # ==================================================
    # PARSE
    # ==================================================

    @abstractmethod
    def parse(
        self,
        response: Any
    ) -> list[dict[str, Any]]:
        """
        Convert raw response into flight records.
        """
        pass

    # ==================================================
    # NORMALIZE
    # ==================================================

    def normalize(
        self,
        flight: dict[str, Any]
    ) -> dict[str, Any]:

        return {

            # ------------------------------------------
            # Flight information
            # ------------------------------------------

            "airline": flight.get(
                "airline"
            ),

            "flight_number": flight.get(
                "flight_number"
            ),

            "origin": flight.get(
                "origin"
            ),

            "destination": flight.get(
                "destination"
            ),

            "departure_date": flight.get(
                "departure_date"
            ),

            "departure_time": flight.get(
                "departure_time"
            ),

            "arrival_time": flight.get(
                "arrival_time"
            ),

            "duration": flight.get(
                "duration"
            ),

            "stops": flight.get(
                "stops",
                0
            ),

            # ------------------------------------------
            # Fare information
            # ------------------------------------------

            "price": flight.get(
                "price"
            ),

            "currency": flight.get(
                "currency",
                "INR"
            ),

            "price_inr": flight.get(
                "price_inr"
            ),

            "exchange_rate": flight.get(
                "exchange_rate"
            ),

            # ------------------------------------------
            # Source
            # ------------------------------------------

            "source": self.source_name,

            # ------------------------------------------
            # Optional information
            # ------------------------------------------

            "return_date": flight.get(
                "return_date"
            ),

            "cabin_class": flight.get(
                "cabin_class"
            ),

            "aircraft": flight.get(
                "aircraft"
            ),

            "ignav_id": flight.get(
                "ignav_id"
            ),

            "self_transfer": flight.get(
                "self_transfer",
                False
            )
        }

    # ==================================================
    # NORMALIZE ALL
    # ==================================================

    def normalize_all(
        self,
        flights: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:

        return [
            self.normalize(flight)
            for flight in flights
        ]