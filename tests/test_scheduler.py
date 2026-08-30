import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api import app
from services.scheduler_service import scheduler

client = TestClient(app)


def test_scheduler_status_telemetry():
    status = scheduler.get_status()
    assert "enabled" in status
    assert "is_job_running" in status
    assert "target_hour_utc" in status
    assert "interval_hours" in status


def test_scheduler_endpoint():
    res = client.get("/api/ingestion/scheduler")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "scheduler" in data
    assert "enabled" in data["scheduler"]
