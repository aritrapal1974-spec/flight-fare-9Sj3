from sqlalchemy.orm import Session

from database.crud import (
    create_alert,
    get_alerts
)


class AlertService:

    @staticmethod
    def create(
        db: Session,
        alert_data: dict
    ):

        return create_alert(
            db,
            alert_data
        )

    @staticmethod
    def get_all(db: Session):

        return get_alerts(db)