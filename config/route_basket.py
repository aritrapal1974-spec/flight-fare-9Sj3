"""
GARUDA: Official MoSPI / DGCA Route Basket Specification.
Centralized repository for domestic aviation route definitions,
distances, annual passenger volume shares, base period prices (P0),
and CPI basket weights.
"""

from typing import Any

OFFICIAL_ROUTE_BASKET: list[dict[str, Any]] = [
    {
        "route_name": "DEL-BOM",
        "origin": "DEL",
        "origin_city": "Delhi",
        "destination": "BOM",
        "destination_city": "Mumbai",
        "distance_km": 1148.0,
        "dgca_traffic_share": 0.22,
        "cpi_weight": 0.22,
        "base_fare_p0": 5100.0,
        "is_metro": True,
        "active": True
    },
    {
        "route_name": "DEL-BLR",
        "origin": "DEL",
        "origin_city": "Delhi",
        "destination": "BLR",
        "destination_city": "Bengaluru",
        "distance_km": 1740.0,
        "dgca_traffic_share": 0.18,
        "cpi_weight": 0.18,
        "base_fare_p0": 6050.0,
        "is_metro": True,
        "active": True
    },
    {
        "route_name": "BOM-BLR",
        "origin": "BOM",
        "origin_city": "Mumbai",
        "destination": "BLR",
        "destination_city": "Bengaluru",
        "distance_km": 842.0,
        "dgca_traffic_share": 0.15,
        "cpi_weight": 0.15,
        "base_fare_p0": 3950.0,
        "is_metro": True,
        "active": True
    },
    {
        "route_name": "DEL-CCU",
        "origin": "DEL",
        "origin_city": "Delhi",
        "destination": "CCU",
        "destination_city": "Kolkata",
        "distance_km": 1305.0,
        "dgca_traffic_share": 0.13,
        "cpi_weight": 0.13,
        "base_fare_p0": 5300.0,
        "is_metro": True,
        "active": True
    },
    {
        "route_name": "BLR-HYD",
        "origin": "BLR",
        "origin_city": "Bengaluru",
        "destination": "HYD",
        "destination_city": "Hyderabad",
        "distance_km": 500.0,
        "dgca_traffic_share": 0.12,
        "cpi_weight": 0.12,
        "base_fare_p0": 3150.0,
        "is_metro": True,
        "active": True
    },
    {
        "route_name": "MAA-DEL",
        "origin": "MAA",
        "origin_city": "Chennai",
        "destination": "DEL",
        "destination_city": "Delhi",
        "distance_km": 1760.0,
        "dgca_traffic_share": 0.11,
        "cpi_weight": 0.11,
        "base_fare_p0": 6150.0,
        "is_metro": True,
        "active": True
    },
    {
        "route_name": "CCU-BOM",
        "origin": "CCU",
        "origin_city": "Kolkata",
        "destination": "BOM",
        "destination_city": "Mumbai",
        "distance_km": 1654.0,
        "dgca_traffic_share": 0.09,
        "cpi_weight": 0.09,
        "base_fare_p0": 5650.0,
        "is_metro": True,
        "active": True
    }
]

ROUTE_BY_NAME: dict[str, dict[str, Any]] = {
    r["route_name"]: r for r in OFFICIAL_ROUTE_BASKET
}
