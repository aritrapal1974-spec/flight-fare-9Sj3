from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.database import get_db
from services.data_cleaning_service import DataCleaningService


router = APIRouter()


@router.get("/outliers")
def get_outlier_audits(
    limit: int = Query(30, ge=5, le=100),
    db: Session = Depends(get_db)
):
    """
    Get transparent outlier logs and automated data quality flags.
    """
    audits = DataCleaningService.get_audit_logs(db, limit=limit)
    return {
        "success": True,
        "count": len(audits),
        "audits": audits
    }
