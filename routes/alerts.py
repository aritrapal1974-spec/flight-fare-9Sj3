from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from services.alert_service import AlertService
from schemas.alert_schema import (
    AlertCreate,
    AlertResponse
)


router = APIRouter()


@router.post(
    "/",
    response_model=AlertResponse
)
def create_price_alert(
    alert: AlertCreate,
    db: Session = Depends(get_db)
):

    return AlertService.create(
        db,
        alert.model_dump()
    )


@router.get(
    "/",
    response_model=list[AlertResponse]
)
def get_price_alerts(
    db: Session = Depends(get_db)
):

    return AlertService.get_all(db)