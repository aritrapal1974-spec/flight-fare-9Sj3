from typing import Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.database import get_db
from services.ingestion_service import IngestionService
from services.scheduler_service import scheduler

router = APIRouter()


class IngestionRunRequest(BaseModel):
    routes: Optional[list[str]] = Field(
        default=None,
        description="Optional list of route names to ingest, e.g. ['DEL-BOM', 'DEL-BLR']. If omitted, processes active routes.",
        json_schema_extra={"example": ["DEL-BOM"]}
    )
    days_ahead: Optional[list[int]] = Field(
        default=[1, 7],
        description="List of advance purchase days ahead to query (e.g. [1, 7, 15, 30, 45]).",
        json_schema_extra={"example": [1, 7]}
    )


@router.post("/run")
def trigger_ingestion_run(
    payload: Optional[IngestionRunRequest] = None,
    db: Session = Depends(get_db)
):
    """
    Trigger a single live data ingestion cycle from the Ignav integration.
    Normalizes quotes into FlightQuote schema, prevents duplicates,
    flags statistical outliers using cohort-scoped Modified Z-Score, and updates APIx.
    """
    target_routes = payload.routes if payload else None
    days_ahead = payload.days_ahead if payload else [1, 7]

    result = IngestionService.run_ingestion_cycle(
        db=db,
        target_routes=target_routes,
        days_ahead_list=days_ahead
    )

    return result


@router.get("/status")
def get_ingestion_status():
    """
    Retrieve current status, last run timestamp, and telemetry metrics of the ingestion pipeline.
    """
    return {
        "success": True,
        **IngestionService.get_status()
    }


@router.get("/scheduler")
def get_scheduler_telemetry():
    """
    Retrieve status and schedule info of the automated daily ingestion background worker.
    """
    return {
        "success": True,
        "scheduler": scheduler.get_status()
    }


@router.post("/trigger-daily")
async def trigger_daily_job():
    """
    Manually trigger the full daily automated ingestion job across all routes and lead-time horizons (T+1..T+45).
    """
    result = await scheduler.trigger_manual_run()
    return result
