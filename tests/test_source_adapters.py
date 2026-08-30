import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api import app
from scrapers.registry import registry

client = TestClient(app)


def test_all_11_sih_sources_registered():
    sources = registry.get_all_sources()
    source_names = [s["name"] for s in sources]

    # 5 Airlines
    assert "IndiGo" in source_names
    assert "Air India" in source_names
    assert "Air India Express" in source_names
    assert "Akasa Air" in source_names
    assert "SpiceJet" in source_names

    # 6 OTAs
    assert "MakeMyTrip" in source_names
    assert "Yatra" in source_names
    assert "EaseMyTrip" in source_names
    assert "Cleartrip" in source_names
    assert "Ixigo" in source_names
    assert "Goibibo" in source_names

    # 1 Aggregator (Live)
    assert "Ignav" in source_names


def test_ignav_is_active_live():
    ignav = registry.get_adapter("ignav")
    assert ignav is not None
    assert ignav.status == "ACTIVE_LIVE"
    assert ignav.source_type == "AGGREGATOR"


def test_airline_adapters_have_compliance_notes():
    indigo = registry.get_adapter("indigo")
    assert indigo is not None
    assert indigo.status == "ADAPTER_READY"
    assert "robots.txt" in indigo.compliance_notes or "NDC" in indigo.compliance_notes


def test_sources_api_endpoint():
    res = client.get("/api/scraper/sources")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["total_sources"] >= 11
    assert data["active_sources"] >= 1
