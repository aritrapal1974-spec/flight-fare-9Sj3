from typing import Any
from scrapers.adapters.base_adapter import BaseSourceAdapter


class IndiGoAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="IndiGo",
            source_type="DIRECT_AIRLINE",
            status="ADAPTER_READY",
            compliance_notes="Direct scraping restricted by robots.txt / Akamai Bot Manager. Adapter architecture ready for official 6E Direct Connect NDC API."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class AirIndiaAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Air India",
            source_type="DIRECT_AIRLINE",
            status="ADAPTER_READY",
            compliance_notes="Direct portal scraping protected by Cloudflare WAF. Adapter architecture ready for Amadeus / Star Alliance NDC credentials."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class AirIndiaExpressAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Air India Express",
            source_type="DIRECT_AIRLINE",
            status="ADAPTER_READY",
            compliance_notes="Requires Navitaire New Skies API credentials per airline Terms of Service."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class AkasaAirAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="Akasa Air",
            source_type="DIRECT_AIRLINE",
            status="ADAPTER_READY",
            compliance_notes="Adapter architecture ready for official Akasa B2B API gateway per ethical scraping guidelines."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []


class SpiceJetAdapter(BaseSourceAdapter):
    def __init__(self):
        super().__init__(
            name="SpiceJet",
            source_type="DIRECT_AIRLINE",
            status="ADAPTER_READY",
            compliance_notes="Direct access requires authorized SpiceJet corporate API token to comply with robots.txt."
        )

    def search(self, origin: str, destination: str, departure_date: str, return_date: str | None = None, passengers: int = 1) -> list[dict[str, Any]]:
        return []
