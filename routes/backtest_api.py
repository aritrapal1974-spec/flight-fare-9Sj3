from typing import Optional
from fastapi import APIRouter, Depends, Query, Body, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.database import get_db
from services.backtest_service import BacktestService
from services.dgca_import_service import DGCAImportService


router = APIRouter()


class DGCAImportRequest(BaseModel):
    csv_content: Optional[str] = Field(
        default=None,
        description="Optional raw CSV content. If omitted, imports from data/dgca_benchmarks_official.csv."
    )


@router.get("/summary")
def get_backtest_summary(
    route: Optional[str] = Query(None, description="Route name like 'DEL-BOM' or 'ALL'"),
    db: Session = Depends(get_db)
):
    """
    Get official 30-day DGCA backtest statistical metrics (MAE, RMSE, Pearson r, MAPE)
    validated against MoSPI eSankhyiki / DGCA monthly tariff statistics.
    """
    metrics = BacktestService.get_backtest_metrics(db, route_name=route)
    return {
        "success": True,
        "source_authority": "Directorate General of Civil Aviation (DGCA) & MoSPI eSankhyiki Portal",
        "route": route or "ALL",
        "metrics": metrics
    }


@router.get("/series")
def get_backtest_series(
    route: Optional[str] = Query(None, description="Route name like 'DEL-BOM' or 'ALL'"),
    db: Session = Depends(get_db)
):
    """
    Get 30-day side-by-side time series of APIx Observed vs DGCA Benchmark.
    """
    series = BacktestService.get_backtest_series(db, route_name=route)
    return {
        "success": True,
        "count": len(series),
        "source_authority": "Directorate General of Civil Aviation (DGCA)",
        "route": route or "ALL",
        "series": series
    }


@router.post("/import")
def import_dgca_dataset(
    payload: Optional[DGCAImportRequest] = None,
    db: Session = Depends(get_db)
):
    """
    Import official DGCA monthly tariff benchmark CSV dataset.
    """
    csv_content = payload.csv_content if payload else None
    result = DGCAImportService.import_from_csv(db=db, csv_content=csv_content)
    return result
