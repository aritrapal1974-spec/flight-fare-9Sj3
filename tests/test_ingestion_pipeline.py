import os
import sys
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api import app
from database.database import SessionLocal
from model.models import Route, FlightQuote, IndexValue
from services.ingestion_service import IngestionService

client = TestClient(app)


class DynamicMockIgnavScraper:
    """Mock scraper with unique run IDs to ensure clean deterministic tests."""
    def __init__(self, run_id: str | None = None):
        self.run_id = run_id or uuid.uuid4().hex[:6]

    def search(self, origin: str, destination: str, departure_date: str):
        return [
            {
                "airline": "IndiGo",
                "airline_code": "6E",
                "flight_number": f"6E-TEST-{self.run_id}",
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "departure_time": "2026-09-08T06:00:00",
                "arrival_time": "2026-09-08T08:15:00",
                "duration": 135,
                "stops": 0,
                "price": 55.0,
                "currency": "USD",
                "price_inr": 5240.0,
                "exchange_rate": 95.27,
                "source": "Ignav",
                "cabin_class": "economy",
                "aircraft": "Airbus A321neo",
                "ignav_id": f"ignav_{self.run_id}_1",
                "self_transfer": False,
            },
            {
                "airline": "Air India",
                "airline_code": "AI",
                "flight_number": f"AI-TEST-{self.run_id}",
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "departure_time": "2026-09-08T09:30:00",
                "arrival_time": "2026-09-08T11:45:00",
                "duration": 135,
                "stops": 0,
                "price": 60.0,
                "currency": "USD",
                "price_inr": 5710.0,
                "exchange_rate": 95.27,
                "source": "Ignav",
                "cabin_class": "economy",
                "aircraft": "Boeing 787-8",
                "ignav_id": f"ignav_{self.run_id}_2",
                "self_transfer": False,
            },
            # Outlier quote
            {
                "airline": "SpiceJet",
                "airline_code": "SG",
                "flight_number": f"SG-OUTLIER-{self.run_id}",
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "departure_time": "2026-09-08T14:00:00",
                "arrival_time": "2026-09-08T16:15:00",
                "duration": 135,
                "stops": 0,
                "price": 500.0,
                "currency": "USD",
                "price_inr": 48000.0,  # > 4.5x base fare
                "exchange_rate": 96.0,
                "source": "Ignav",
                "cabin_class": "economy",
                "aircraft": "Boeing 737",
                "ignav_id": f"ignav_{self.run_id}_outlier",
                "self_transfer": False,
            }
        ]


def test_ingestion_service_normalization_and_insertion():
    db = SessionLocal()
    run_id = uuid.uuid4().hex[:6]
    try:
        mock_scraper = DynamicMockIgnavScraper(run_id=run_id)
        result = IngestionService.run_ingestion_cycle(
            db=db,
            target_routes=["DEL-BOM"],
            days_ahead_list=[7],
            scraper_instance=mock_scraper,
        )

        assert result["success"] is True
        assert result["source"] == "Ignav"
        assert result["quotes_retrieved"] == 3
        assert result["quotes_normalized"] == 3
        assert result["quotes_inserted"] >= 2
        assert result["outliers_flagged"] >= 1

        # Verify quote in DB
        quote = db.query(FlightQuote).filter(
            FlightQuote.flight_number == f"6E-TEST-{run_id}",
            FlightQuote.source == "Ignav",
        ).first()
        assert quote is not None
        assert quote.airline == "IndiGo"
        assert quote.total_fare == 5240.0
        assert quote.is_outlier is False

        # Verify outlier in DB
        outlier = db.query(FlightQuote).filter(
            FlightQuote.flight_number == f"SG-OUTLIER-{run_id}",
            FlightQuote.source == "Ignav",
        ).first()
        assert outlier is not None
        assert outlier.is_outlier is True

    finally:
        # Cleanup test records
        db.query(FlightQuote).filter(FlightQuote.flight_number.like(f"%{run_id}%")).delete(synchronize_session=False)
        db.commit()
        db.close()


def test_duplicate_prevention_on_second_run():
    db = SessionLocal()
    run_id = uuid.uuid4().hex[:6]
    try:
        mock_scraper = DynamicMockIgnavScraper(run_id=run_id)
        # First run
        result_first = IngestionService.run_ingestion_cycle(
            db=db,
            target_routes=["DEL-BOM"],
            days_ahead_list=[7],
            scraper_instance=mock_scraper,
        )
        assert result_first["quotes_inserted"] >= 2

        # Second run with exact same data
        result_second = IngestionService.run_ingestion_cycle(
            db=db,
            target_routes=["DEL-BOM"],
            days_ahead_list=[7],
            scraper_instance=mock_scraper,
        )

        assert result_second["success"] is True
        assert result_second["duplicates_skipped"] >= 2
        assert result_second["quotes_inserted"] == 0

    finally:
        db.query(FlightQuote).filter(FlightQuote.flight_number.like(f"%{run_id}%")).delete(synchronize_session=False)
        db.commit()
        db.close()


def test_ingestion_status_endpoint():
    res = client.get("/api/ingestion/status")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["source"] == "Ignav"
    assert "current_status" in data
    assert "latest_run_metrics" in data


def test_ingestion_run_api_endpoint():
    res = client.post(
        "/api/ingestion/run",
        json={"routes": ["DEL-BOM"], "days_ahead": [7]}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["source"] == "Ignav"
    assert "quotes_retrieved" in data
    assert "quotes_inserted" in data
    assert "duplicates_skipped" in data
