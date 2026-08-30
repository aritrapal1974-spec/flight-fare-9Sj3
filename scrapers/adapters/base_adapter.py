from abc import ABC, abstractmethod
from typing import Any


class BaseSourceAdapter(ABC):
    """
    Unified Base Class for all GARUDA Airline and OTA Data Adapters.
    Tracks provenance, capabilities, compliance status, and telemetry.
    """

    def __init__(
        self,
        name: str,
        source_type: str,  # 'AGGREGATOR', 'DIRECT_AIRLINE', 'OTA'
        status: str,       # 'ACTIVE_LIVE', 'ADAPTER_READY', 'PLANNED'
        supported_routes: list[str] | None = None,
        supported_windows: list[str] | None = None,
        compliance_notes: str = ""
    ):
        self.name = name
        self.source_type = source_type
        self.status = status
        self.supported_routes = supported_routes or ["DEL-BOM", "DEL-BLR", "BOM-BLR", "DEL-CCU", "BLR-HYD", "MAA-DEL", "CCU-BOM"]
        self.supported_windows = supported_windows or ["T+1", "T+7", "T+15", "T+30", "T+45"]
        self.compliance_notes = compliance_notes
        self.last_collection_timestamp: str | None = None
        self.total_quotes_collected: int = 0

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
        Execute fare search through the source.
        """
        pass

    def get_metadata(self) -> dict[str, Any]:
        """
        Return structured source metadata for auditability and government API exposure.
        """
        return {
            "name": self.name,
            "source_type": self.source_type,
            "status": self.status,
            "supported_routes": self.supported_routes,
            "supported_windows": self.supported_windows,
            "compliance_notes": self.compliance_notes,
            "last_collection": self.last_collection_timestamp,
            "total_quotes_collected": self.total_quotes_collected
        }
