import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.route_basket import OFFICIAL_ROUTE_BASKET, ROUTE_BY_NAME
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


def test_route_basket_specification():
    assert len(OFFICIAL_ROUTE_BASKET) == 7

    # Check key sectors
    expected_sectors = ["DEL-BOM", "DEL-BLR", "BOM-BLR", "DEL-CCU", "BLR-HYD", "MAA-DEL", "CCU-BOM"]
    for sector in expected_sectors:
        assert sector in ROUTE_BY_NAME
        r = ROUTE_BY_NAME[sector]
        assert r["distance_km"] > 400
        assert r["base_fare_p0"] > 3000
        assert r["cpi_weight"] > 0

    # Total weights must sum to 1.0 (or within floating precision 0.99 - 1.01)
    total_weight = sum(r["cpi_weight"] for r in OFFICIAL_ROUTE_BASKET)
    assert abs(total_weight - 1.0) < 0.02


def test_route_basket_api_endpoint():
    res = client.get("/api/index/routes")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["total_routes"] == 7
