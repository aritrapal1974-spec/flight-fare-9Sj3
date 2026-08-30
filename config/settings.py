import os
from dotenv import load_dotenv

load_dotenv()


class Settings:

    APP_NAME = os.getenv(
        "APP_NAME",
        "Flight Fare Intelligence API"
    )

    APP_ENV = os.getenv(
        "APP_ENV",
        "development"
    )

    DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./flights.db"
)

    SCRAPER_TIMEOUT = int(
        os.getenv("SCRAPER_TIMEOUT", "60")
    )

    REQUEST_DELAY = float(
        os.getenv("REQUEST_DELAY", "2")
    )

    IGNAV_API_KEY = os.getenv("IGNAV_API_KEY")

    CURRENCY_API_URL = os.getenv(
        "CURRENCY_API_URL",
        "https://api.frankfurter.app/latest"
    )

    LOG_LEVEL = os.getenv(
        "LOG_LEVEL",
        "INFO"
    )

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000"
        ).split(",")
        if origin.strip()
    ]


settings = Settings()