from typing import Any
from scrapers.adapters.base_adapter import BaseSourceAdapter


class MakeMyTripAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="MakeMyTrip",
            source_type="OTA",
            status="ADAPTER_READY",
            compliance_notes="Direct web scraping blocked by robots.txt / PerimeterX. Adapter prepared for MMT Affiliate REST API integration."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class YatraAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Yatra",
            source_type="OTA",
            status="ADAPTER_READY",
            compliance_notes="Requires Yatra Corporate Travel API key. Ethical policy avoids unauthorized bot scraping."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class EaseMyTripAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="EaseMyTrip",
            source_type="OTA",
            status="ADAPTER_READY",
            compliance_notes="Adapter architecture ready for EaseMyTrip B2B search endpoint."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class CleartripAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Cleartrip",
            source_type="OTA",
            status="ADAPTER_READY",
            compliance_notes="Adapter interface ready for Cleartrip Developer API."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class IxigoAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Ixigo",
            source_type="OTA",
            status="ADAPTER_READY",
            compliance_notes="Requires Ixigo Meta-Search API agreement per Terms of Service."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class GoibiboAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Goibibo",
            source_type="OTA",
            status="ADAPTER_READY",
            compliance_notes="Subject to MakeMyTrip Group data access policies and robots.txt restrictions."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []
