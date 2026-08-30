import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


def test_root_and_health():
    res = client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "operational"
    assert "GARUDA" in data["platform"]
    assert "version" in data

    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["database"] == "up"


def test_apix_index_endpoints():
    # 1. Current Index
    res_cur = client.get("/api/index/current")
    assert res_cur.status_code == 200
    data_cur = res_cur.json()
    assert "apix_index" in data_cur
    assert data_cur["apix_index"] > 90.0
    assert len(data_cur["routes"]) > 0

    # 2. History
    res_hist = client.get("/api/index/history")
    assert res_hist.status_code == 200
    assert res_hist.json()["count"] > 10

    # 3. Route basket
    res_routes = client.get("/api/index/routes")
    assert res_routes.status_code == 200
    assert res_routes.json()["total_routes"] >= 7

    # 4. Lead-time curves
    res_lt = client.get("/api/index/lead-time?route=DEL-BOM")
    assert res_lt.status_code == 200
    assert len(res_lt.json()["windows"]) == 5

    # 5. Fare decomposition
    res_decomp = client.get("/api/index/fare-decomposition?route=DEL-BOM")
    assert res_decomp.status_code == 200
    assert "base_fare" in res_decomp.json()["decomposition"]


def test_dgca_backtest_endpoints():
    # Summary metrics
    res_sum = client.get("/api/backtest/summary")
    assert res_sum.status_code == 200
    metrics = res_sum.json()["metrics"]
    assert metrics["evaluation_period_days"] == 30
    assert metrics["mae_inr"] > 0
    assert metrics["pearson_correlation"] > 0.85

    # Series
    res_ser = client.get("/api/backtest/series")
    assert res_ser.status_code == 200
    assert len(res_ser.json()["series"]) > 0


def test_ml_prediction_and_buy_wait():
    # 1. Buy vs Wait recommendation
    res_bw = client.get("/api/predict/buy-vs-wait?origin=DEL&destination=BOM&departure_date=2026-09-05&current_price=5400")
    assert res_bw.status_code == 200
    rec = res_bw.json()["recommendation"]
    assert "action" in rec
    assert "confidence_score" in rec
    assert len(rec["projected_7d_curve"]) == 7

    # 2. Fare prediction
    payload = {
        "origin": "DEL",
        "destination": "BOM",
        "departure_date": "2026-09-10",
        "airline": "IndiGo",
        "stops": 0,
        "departure_time": "08:30"
    }
    res_pred = client.post("/api/predict/fare", json=payload)
    assert res_pred.status_code == 200
    pred = res_pred.json()["prediction"]
    assert pred["predicted_fare_inr"] > 3000
    assert len(pred["drivers"]) == 4

    # 3. 30-day forecast
    res_fc = client.get("/api/predict/forecast-30d?origin=DEL&destination=BOM")
    assert res_fc.status_code == 200
    assert len(res_fc.json()["forecast"]) == 30


def test_garuda_flights_search():
    # 1. Airport autocomplete
    res_air = client.get("/api/flights/airports")
    assert res_air.status_code == 200
    assert len(res_air.json()["airports"]) >= 8

    # 2. Flight search
    res_srch = client.get("/api/flights/search?origin=DEL&destination=BOM&sort=best")
    assert res_srch.status_code == 200
    data = res_srch.json()
    assert data["total_found"] > 0
    assert len(data["flights"]) > 0
    assert "top_best" in data
    assert "top_cheapest" in data


def test_data_quality_audit():
    res_aud = client.get("/api/audit/outliers")
    assert res_aud.status_code == 200
    assert res_aud.json()["count"] > 0


def test_live_ingestion_endpoints():
    res_status = client.get("/api/ingestion/status")
    assert res_status.status_code == 200
    data = res_status.json()
    assert data["success"] is True
    assert data["source"] == "Ignav"
    assert "latest_run_metrics" in data
