from sqlalchemy import Integer, cast
from sqlalchemy.orm import Session

from model.flight import Flight
from model.alert import Alert


def flight_identity_key(flight_data: dict) -> tuple[str, str, str, str, str, str, str, str]:
    """
    Stable identity for a flight record.

    Price, price_inr, exchange_rate, and scraped_at are intentionally excluded
    because they can legitimately change across searches.
    """
    return (
        str(flight_data.get("source") or "").strip(),
        str(flight_data.get("airline") or "").strip(),
        str(flight_data.get("flight_number") or "").strip(),
        str(flight_data.get("origin") or "").strip().upper(),
        str(flight_data.get("destination") or "").strip().upper(),
        str(flight_data.get("departure_date") or "").strip(),
        str(flight_data.get("departure_time") or "").strip(),
        str(flight_data.get("arrival_time") or "").strip(),
    )


def get_flight_by_identity(db: Session, flight_data: dict):
    identity = flight_identity_key(flight_data)
    return db.query(Flight).filter(
        Flight.source == identity[0],
        Flight.airline == identity[1],
        Flight.flight_number == identity[2],
        Flight.origin == identity[3],
        Flight.destination == identity[4],
        Flight.departure_date == identity[5],
        Flight.departure_time == identity[6],
        Flight.arrival_time == identity[7],
    ).first()


# ==================================================
# FLIGHT OPERATIONS
# ==================================================

def create_flight(
    db: Session,
    flight_data: dict
):
    """
    Create or update a single flight record without committing per record.
    """

    existing = get_flight_by_identity(db, flight_data)

    if existing is not None:
        existing.price = flight_data.get("price")
        existing.currency = flight_data.get("currency", existing.currency or "INR")
        existing.price_inr = flight_data.get("price_inr")
        existing.exchange_rate = flight_data.get("exchange_rate")
        existing.duration = flight_data.get("duration", existing.duration)
        existing.stops = flight_data.get("stops", existing.stops or 0)
        existing.scraped_at = existing.scraped_at
        db.add(existing)
        db.flush()
        return existing

    flight = Flight(
        airline=flight_data.get("airline"),
        flight_number=flight_data.get("flight_number"),
        origin=flight_data.get("origin"),
        destination=flight_data.get("destination"),
        departure_date=flight_data.get("departure_date"),
        departure_time=flight_data.get("departure_time"),
        arrival_time=flight_data.get("arrival_time"),
        duration=flight_data.get("duration"),
        stops=flight_data.get("stops", 0),
        price=flight_data.get("price"),
        currency=flight_data.get("currency", "INR"),
        price_inr=flight_data.get("price_inr"),
        exchange_rate=flight_data.get("exchange_rate"),
        source=flight_data.get("source"),
    )

    db.add(flight)
    db.flush()
    return flight


# ==================================================
# CREATE MULTIPLE FLIGHTS
# ==================================================

def create_flights(
    db: Session,
    flights: list[dict]
):
    """
    Save multiple flight records in one transaction without creating duplicates.

    If the same stable identity appears more than once in the batch, the final
    occurrence wins. This prevents duplicates while still updating the current
    fare fields when the same flight is observed again with a new price.
    """

    latest_by_identity: dict[tuple, dict] = {}

    for flight_data in flights:
        latest_by_identity[flight_identity_key(flight_data)] = flight_data

    created_flights = []

    try:
        with db.begin():
            for flight_data in latest_by_identity.values():
                existing = get_flight_by_identity(db, flight_data)

                if existing is not None:
                    existing.price = flight_data.get("price")
                    existing.currency = flight_data.get("currency", existing.currency or "INR")
                    existing.price_inr = flight_data.get("price_inr")
                    existing.exchange_rate = flight_data.get("exchange_rate")
                    existing.duration = flight_data.get("duration", existing.duration)
                    existing.stops = flight_data.get("stops", existing.stops or 0)
                    db.add(existing)
                    created_flights.append(existing)
                    continue

                flight = Flight(
                    airline=flight_data.get("airline"),
                    flight_number=flight_data.get("flight_number"),
                    origin=flight_data.get("origin"),
                    destination=flight_data.get("destination"),
                    departure_date=flight_data.get("departure_date"),
                    departure_time=flight_data.get("departure_time"),
                    arrival_time=flight_data.get("arrival_time"),
                    duration=flight_data.get("duration"),
                    stops=flight_data.get("stops", 0),
                    price=flight_data.get("price"),
                    currency=flight_data.get("currency", "INR"),
                    price_inr=flight_data.get("price_inr"),
                    exchange_rate=flight_data.get("exchange_rate"),
                    source=flight_data.get("source"),
                )

                db.add(flight)
                created_flights.append(flight)

            db.flush()

    except Exception:
        db.rollback()
        raise

    return created_flights


# ==================================================
# GET FLIGHTS
# ==================================================

def get_flights(
    db: Session,
    origin: str | None = None,
    destination: str | None = None,
    departure_date: str | None = None,
    max_price_inr: float | None = None,
    max_stops: int | None = None,
    sort: str = "price_inr_asc",
    page: int = 1,
    limit: int = 20,
):
    """
    Retrieve saved flights with efficient SQLAlchemy-side filtering,
    sorting, and pagination.
    """

    query = db.query(Flight)

    if origin:
        query = query.filter(
            Flight.origin == origin.strip().upper()
        )

    if destination:
        query = query.filter(
            Flight.destination == destination.strip().upper()
        )

    if departure_date:
        query = query.filter(
            Flight.departure_date == str(departure_date)
        )

    if max_price_inr is not None:
        query = query.filter(
            Flight.price_inr.isnot(None)
        ).filter(
            Flight.price_inr <= max_price_inr
        )

    if max_stops is not None:
        query = query.filter(
            Flight.stops <= max_stops
        )

    sort_map = {
        "price_inr_asc": Flight.price_inr.asc(),
        "price_inr_desc": Flight.price_inr.desc(),
        "duration_asc": cast(Flight.duration, Integer).asc(),
        "duration_desc": cast(Flight.duration, Integer).desc(),
    }

    order_by = sort_map.get(sort, Flight.price_inr.asc())
    query = query.order_by(order_by.nulls_last())

    total = query.count()

    page = max(1, page)
    limit = max(1, min(limit, 100))
    offset = (page - 1) * limit

    flights = query.offset(offset).limit(limit).all()

    return flights, {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": max(1, (total + limit - 1) // limit) if total else 1,
    }


# ==================================================
# GET FLIGHT BY ID
# ==================================================

def get_flight(
    db: Session,
    flight_id: int
):
    """
    Retrieve one flight by ID.
    """

    return db.query(
        Flight
    ).filter(
        Flight.id == flight_id
    ).first()


# ==================================================
# ALERT OPERATIONS
# ==================================================

def create_alert(
    db: Session,
    alert_data: dict
):
    """
    Create and save an alert.
    """

    alert = Alert(
        **alert_data
    )

    db.add(alert)

    db.commit()

    db.refresh(alert)

    return alert


def get_alerts(
    db: Session
):
    """
    Retrieve active alerts.
    """

    return db.query(
        Alert
    ).filter(
        Alert.active == True
    ).all()