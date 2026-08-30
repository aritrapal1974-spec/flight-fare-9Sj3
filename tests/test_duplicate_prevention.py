from database.database import SessionLocal
from database.crud import create_flights, get_flights
from model.flight import Flight


def _reset_flights_table():
    db = SessionLocal()
    try:
        db.query(Flight).filter(Flight.origin == 'MAA', Flight.destination == 'BOM').delete(synchronize_session=False)
        db.commit()
    finally:
        db.close()


def test_new_flight_is_inserted():
    _reset_flights_table()

    flight = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }

    db = SessionLocal()
    try:
        created = create_flights(db, [flight])
        assert len(created) == 1
        assert db.query(Flight).filter(Flight.flight_number == '6E 123', Flight.origin == 'MAA').count() == 1
    finally:
        db.close()
        _reset_flights_table()


def test_exact_same_flight_inserted_twice_only_one_row():
    _reset_flights_table()

    flight = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }

    db = SessionLocal()
    try:
        create_flights(db, [flight])
        create_flights(db, [flight])
        assert db.query(Flight).filter(Flight.flight_number == '6E 123', Flight.origin == 'MAA').count() == 1
    finally:
        db.close()
        _reset_flights_table()


def test_same_flight_with_changed_price_stays_one_row():
    _reset_flights_table()

    flight = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }

    changed = {**flight, 'price': 130.0, 'price_inr': 10800.0, 'exchange_rate': 83.0}

    db = SessionLocal()
    try:
        create_flights(db, [flight])
        create_flights(db, [changed])
        records = db.query(Flight).filter(Flight.flight_number == '6E 123', Flight.origin == 'MAA').all()
        assert len(records) == 1
        assert records[0].price == 130.0
        assert records[0].price_inr == 10800.0
    finally:
        db.close()
        _reset_flights_table()


def test_same_flight_from_different_source_separate_row():
    _reset_flights_table()

    flight_a = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }
    flight_b = {**flight_a, 'source': 'Cleartrip'}

    db = SessionLocal()
    try:
        create_flights(db, [flight_a, flight_b])
        assert db.query(Flight).filter(Flight.flight_number == '6E 123', Flight.origin == 'MAA').count() == 2
    finally:
        db.close()
        _reset_flights_table()


def test_different_flight_number_separate_row():
    _reset_flights_table()

    flight_a = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }
    flight_b = {**flight_a, 'flight_number': '6E 456'}

    db = SessionLocal()
    try:
        create_flights(db, [flight_a, flight_b])
        assert db.query(Flight).filter(Flight.origin == 'MAA', Flight.destination == 'BOM').count() == 2
    finally:
        db.close()
        _reset_flights_table()


def test_different_departure_time_separate_row():
    _reset_flights_table()

    flight_a = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }
    flight_b = {**flight_a, 'departure_time': '2026-09-24T10:00:00'}

    db = SessionLocal()
    try:
        create_flights(db, [flight_a, flight_b])
        assert db.query(Flight).filter(Flight.origin == 'MAA', Flight.destination == 'BOM').count() == 2
    finally:
        db.close()
        _reset_flights_table()


def test_batch_with_duplicates_ignores_duplicate_identities():
    _reset_flights_table()

    flight = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 115.0,
        'currency': 'USD',
        'price_inr': 9600.0,
        'exchange_rate': 83.5,
        'source': 'Ignav',
    }

    db = SessionLocal()
    try:
        create_flights(db, [flight, {**flight, 'price': 130.0}, {**flight, 'price': 118.0}])
        records = db.query(Flight).filter(Flight.origin == 'MAA', Flight.destination == 'BOM').all()
        assert len(records) == 1
        assert records[0].price == 118.0
    finally:
        db.close()
        _reset_flights_table()


def test_transaction_rollback_on_error():
    _reset_flights_table()

    flight = {
        'airline': 'IndiGo',
        'flight_number': '6E 123',
        'origin': 'MAA',
        'destination': 'BOM',
        'departure_date': '2026-09-24',
        'departure_time': '2026-09-24T09:00:00',
        'arrival_time': '2026-09-24T11:00:00',
        'duration': '120',
        'stops': 0,
        'price': 120.0,
        'currency': 'USD',
        'price_inr': 10000.0,
        'exchange_rate': 83.33,
        'source': 'Ignav',
    }

    db = SessionLocal()
    try:
        try:
            with db.begin():
                db.add(Flight(**flight))
                raise ValueError('forced rollback')
        except ValueError:
            pass
        assert db.query(Flight).filter(Flight.flight_number == '6E 123', Flight.origin == 'MAA').count() == 0
    finally:
        db.close()
        _reset_flights_table()
