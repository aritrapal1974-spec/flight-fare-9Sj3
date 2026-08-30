from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import desc

from model.models import OutlierAudit


class DataCleaningService:

    @staticmethod
    def get_audit_logs(db: Session, limit: int = 30) -> list[dict[str, Any]]:
        """
        Retrieve auditable quality check logs and flagged outliers.
        """
        audits = db.query(OutlierAudit).order_by(desc(OutlierAudit.timestamp)).limit(limit).all()

        return [
            {
                "id": a.id,
                "quote_id": a.quote_id,
                "route_name": a.route_name,
                "airline": a.airline,
                "observed_fare": a.observed_fare,
                "route_mean_fare": a.route_mean_fare,
                "route_std_fare": a.route_std_fare,
                "z_score": a.z_score,
                "rule_triggered": a.rule_triggered,
                "action_taken": a.action_taken,
                "timestamp": a.timestamp.isoformat() if a.timestamp else "N/A"
            }
            for a in audits
        ]
