import io
import csv
from typing import Optional, Literal
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from database.database import get_db
from services.index_service import IndexService
from services.lead_time_service import LeadTimeService


router = APIRouter()


@router.get("/current")
def get_current_index(db: Session = Depends(get_db)):
    """
    Get the latest Real-Time Airfare Price Index (APIx) values for India with methodology and provenance.
    """
    return IndexService.get_current_apix(db)


@router.get("/history")
def get_index_history(
    route: Optional[str] = Query(None, description="Specific route like 'DEL-BOM' or 'ALL-INDIA'"),
    frequency: Literal["daily", "weekly", "monthly"] = Query("daily", description="Time aggregation frequency"),
    limit: int = Query(40, ge=5, le=100),
    db: Session = Depends(get_db)
):
    """
    Get historical APIx index series across daily, weekly, or monthly frequencies.
    """
    history = IndexService.get_index_history(db, route_name=route, frequency=frequency, limit=limit)
    return {
        "success": True,
        "count": len(history),
        "route": route or "ALL-INDIA",
        "frequency": frequency,
        "data": history
    }


@router.get("/routes")
def get_route_basket(db: Session = Depends(get_db)):
    """
    Get the official MoSPI/DGCA representative route basket and weights.
    """
    routes = IndexService.get_route_basket(db)
    return {
        "success": True,
        "total_routes": len(routes),
        "routes": routes
    }


@router.get("/lead-time")
def get_lead_time_curve(
    route: Optional[str] = Query(None, description="Route name like 'DEL-BOM' or 'ALL'"),
    db: Session = Depends(get_db)
):
    """
    Get fare curves across advance-purchase windows (T+1, T+7, T+15, T+30, T+45).
    """
    curve = LeadTimeService.get_lead_time_curves(db, route_name=route)
    return {
        "success": True,
        "route": route or "ALL",
        "windows": curve
    }


@router.get("/fare-decomposition")
def get_fare_decomposition(
    route: Optional[str] = Query(None, description="Route name like 'DEL-BOM' or 'ALL'"),
    db: Session = Depends(get_db)
):
    """
    Get decomposition of fare into Base Fare, Fuel Surcharge, UDF, and Taxes.
    """
    decomp = LeadTimeService.get_fare_decomposition(db, route_name=route)
    return {
        "success": True,
        "route": route or "ALL",
        "decomposition": decomp
    }


@router.get("/export")
def export_index_csv(
    route: Optional[str] = Query("ALL-INDIA"),
    frequency: Literal["daily", "weekly", "monthly"] = Query("daily"),
    db: Session = Depends(get_db)
):
    """
    Export the Airfare Price Index dataset as a downloadable CSV for official MoSPI / RBI reporting.
    """
    history = IndexService.get_index_history(db, route_name=route, frequency=frequency, limit=100)
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Date", "Route", "Frequency", "APIx_Index", "Representative_Price_INR",
        "DoD_Change_Pct", "MoM_Change_Pct", "Sample_Count"
    ])
    
    for row in history:
        writer.writerow([
            row["date"],
            row["route_name"],
            row.get("frequency", frequency),
            row["apix_index"],
            row["representative_price"],
            row["dod_change_pct"],
            row["mom_change_pct"],
            row.get("sample_count", 0)
        ])
        
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=apix_airfare_price_index_{route.lower()}_{frequency}.csv"}
    )
