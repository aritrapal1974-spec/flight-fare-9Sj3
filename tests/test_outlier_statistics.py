import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.models import Route
from services.ingestion_service import IngestionService


def test_modified_z_score_with_bom_blr_distribution():
    route = Route(
        id=3,
        route_name="BOM-BLR",
        origin="BOM",
        destination="BLR",
        distance_km=842.0,
        base_fare_p0=3950.0,
        cpi_weight=0.15,
        dgca_traffic_share=0.15,
        active=True
    )

    # Typical real-world fares on BOM-BLR (T+1 and T+7)
    sample_fares = [
        5055.67, 5055.67, 5246.45, 5246.45, 5723.40, 6391.13, 6486.52, 6486.52,
        7345.03, 7440.42, 7726.59, 8012.76, 8298.93, 8489.71, 8680.49, 8871.27,
        8871.27, 9062.05, 9539.00, 9825.17, 9920.56, 10302.12, 10874.46, 11446.80,
        12390.70, 13150.00, 14200.00,
        # Real extreme anomalies
        18500.00, 19841.12, 45000.00
    ]

    quotes = [
        {
            "route_name": "BOM-BLR",
            "airline": "IndiGo",
            "flight_number": f"6E-{i}",
            "departure_date": "2026-09-06",
            "departure_time": "08:00",
            "total_fare": fare,
            "lead_time_window": "T+7",
        }
        for i, fare in enumerate(sample_fares)
    ]

    classified = IngestionService._classify_cohort_outliers(
        quotes=quotes,
        route=route,
        lead_window="T+7"
    )

    outliers = [q for q in classified if q["is_outlier"]]
    inliers = [q for q in classified if not q["is_outlier"]]

    # Verify that core commercial fares (₹7k - ₹14k) are preserved as inliers
    assert len(inliers) >= 25
    # Verify that only extreme fare surges (₹18.5k, ₹19.8k, ₹45k) are flagged
    assert len(outliers) <= 4

    # Verify specific examples
    median_quote = next(q for q in classified if q["total_fare"] == 8871.27)
    assert median_quote["is_outlier"] is False
    assert median_quote["z_score"] <= 1.0

    extreme_outlier = next(q for q in classified if q["total_fare"] == 45000.00)
    assert extreme_outlier["is_outlier"] is True
    assert extreme_outlier["z_score"] > 3.0


def test_mad_zero_fallback():
    route = Route(id=1, route_name="DEL-BOM", base_fare_p0=5100.0, active=True)
    # All identical fares (MAD would be 0)
    quotes = [
        {"route_name": "DEL-BOM", "airline": "IndiGo", "flight_number": f"6E-{i}", "total_fare": 5200.0}
        for i in range(10)
    ]
    # Add one extreme anomaly
    quotes.append({"route_name": "DEL-BOM", "airline": "IndiGo", "flight_number": "6E-OUT", "total_fare": 25000.0})

    classified = IngestionService._classify_cohort_outliers(quotes, route, "T+7")
    outliers = [q for q in classified if q["is_outlier"]]
    inliers = [q for q in classified if not q["is_outlier"]]

    assert len(inliers) == 10
    assert len(outliers) == 1
    assert outliers[0]["flight_number"] == "6E-OUT"


def test_small_sample_fallback():
    route = Route(id=1, route_name="DEL-BOM", base_fare_p0=5100.0, active=True)
    # n < 3 quotes
    quotes = [
        {"route_name": "DEL-BOM", "airline": "IndiGo", "flight_number": "6E-1", "total_fare": 6120.0},
        {"route_name": "DEL-BOM", "airline": "Air India", "flight_number": "AI-2", "total_fare": 6300.0}
    ]

    classified = IngestionService._classify_cohort_outliers(quotes, route, "T+7")
    assert all(q["is_outlier"] is False for q in classified)
