from typing import Any
from scrapers.orchestrator import ScraperOrchestrator
from scrapers.ignav.scraper import IgnavScraper
from scrapers.adapters.base_adapter import BaseSourceAdapter
from scrapers.adapters.ignav_adapter import IgnavSourceAdapter
from scrapers.adapters.airline_adapters import (
    IndiGoAdapter, AirIndiaAdapter, AirIndiaExpressAdapter, AkasaAirAdapter, SpiceJetAdapter
)
from scrapers.adapters.ota_adapters import (
    MakeMyTripAdapter, YatraAdapter, EaseMyTripAdapter, CleartripAdapter, IxigoAdapter, GoibiboAdapter
)


class SourceAdapterRegistry:
    """
    Registry of all 11 SIH-Mandated Airline & OTA Sources.
    Tracks status, supported routes, advance windows, and compliance policies.
    """
    def __init__(self):
        self.adapters: dict[str, BaseSourceAdapter] = {
            "ignav": IgnavSourceAdapter(),
            "indigo": IndiGoAdapter(),
            "air_india": AirIndiaAdapter(),
            "air_india_express": AirIndiaExpressAdapter(),
            "akasa_air": AkasaAirAdapter(),
            "spicejet": SpiceJetAdapter(),
            "makemytrip": MakeMyTripAdapter(),
            "yatra": YatraAdapter(),
            "easemytrip": EaseMyTripAdapter(),
            "cleartrip": CleartripAdapter(),
            "ixigo": IxigoAdapter(),
            "goibibo": GoibiboAdapter(),
        }

    def get_all_sources(self) -> list[dict[str, Any]]:
        return [adapter.get_metadata() for adapter in self.adapters.values()]

    def get_active_adapters(self) -> list[BaseSourceAdapter]:
        return [a for a in self.adapters.values() if a.status == "ACTIVE_LIVE"]

    def get_adapter(self, source_name: str) -> BaseSourceAdapter | None:
        return self.adapters.get(source_name.lower().replace(" ", "_"))


registry = SourceAdapterRegistry()


def create_orchestrator() -> ScraperOrchestrator:
    orchestrator = ScraperOrchestrator()
    orchestrator.register(IgnavScraper())
    return orchestrator