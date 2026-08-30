import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api import app
from database.database import SessionLocal
from services.dgca_import_service import DGCAImportService
from services.backtest_service import BacktestService

client = TestClient(app)


def test_dgca_csv_import_and_metrics():
    db = SessionLocal()
    try:
        result = DGCAImportService.import_from_csv(db=db)
        assert result["success"] is True
        assert result["rows_imported"] > 0
        assert "DEL-BOM" in result["evaluation_routes"]

        metrics = BacktestService.get_backtest_metrics(db, route_name="DEL-BOM")
        assert metrics["total_observations"] > 0
        assert metrics["mae_inr"] >= 0
        assert "validation_grade" in metrics
    finally:
        db.close()


def test_dgca_import_api_endpoint():
    res = client.post("/api/backtest/import", json={})
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["rows_imported"] > 0


def test_backtest_summary_endpoint():
    res = client.get("/api/backtest/summary?route=DEL-BOM")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "source_authority" in data
    assert data["metrics"]["total_observations"] > 0
