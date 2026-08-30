from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from config.settings import settings


engine = create_engine(
    settings.DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


Base = declarative_base()


def ensure_flight_identity_index():
    """
    Create a database-level uniqueness index for the stable flight identity.

    This is intentionally safe for development: it will be created if missing,
    but if the existing SQLite DB already contains duplicates, the index creation
    will fail and should be handled with a backup + dedupe migration.
    """
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS idx_flights_stable_identity
                ON flights (
                    source,
                    airline,
                    flight_number,
                    origin,
                    destination,
                    departure_date,
                    departure_time,
                    arrival_time
                )
                """
            )
        )


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()