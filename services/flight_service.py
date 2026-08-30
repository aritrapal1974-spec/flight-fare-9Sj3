from sqlalchemy.orm import Session

from database.crud import get_flights


class FlightService:

    @staticmethod
    def search_flights(
        db: Session,
        origin: str = None,
        destination: str = None
    ):

        return get_flights(
            db,
            origin,
            destination
        )