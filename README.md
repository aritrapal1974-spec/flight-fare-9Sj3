# Flight Fare Intelligence API

A lightweight FastAPI backend for scraping and storing flight fares from multiple providers, with currency conversion and database-backed retrieval.

## Project purpose

This project exists as a backend foundation for:
- flight search orchestration
- provider-based scraping
- fare normalization
- currency conversion
- saved flight retrieval
- future fare-history analysis and frontend integration

## Current architecture

- API entrypoint: `api.py`
- Route layer: `routes/`
- Service layer: `services/`
- Scraper abstraction and orchestration: `scrapers/`
- Database layer: `database/`
- Models: `model/`
- Schemas: `schemas/`

## Folder structure

```text
flightfare/
├── api.py
├── README.md
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── config/
│   ├── __init__.py
│   └── settings.py
├── database/
│   ├── __init__.py
│   ├── crud.py
│   └── database.py
├── model/
│   ├── __init__.py
│   ├── alert.py
│   └── flight.py
├── routes/
│   ├── __init__.py
│   ├── alerts.py
│   ├── flights.py
│   └── scraper.py
├── schemas/
│   ├── __init__.py
│   ├── alert_schema.py
│   └── flight_schema.py
├── services/
│   ├── __init__.py
│   ├── alert_service.py
│   ├── currency_service.py
│   ├── flight_service.py
│   └── scraper_service.py
├── scrapers/
│   ├── __init__.py
│   ├── base_scraper.py
│   ├── normalizer.py
│   ├── orchestrator.py
│   ├── registry.py
│   ├── ignav/
│   │   ├── __init__.py
│   │   └── scraper.py
│   └── ...
├── data/
├── tests/
│   └── test_health_and_flights.py
└── utils/
    └── __init__.py
```

## Setup

1. Create a virtual environment.
2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and set values.
4. Start the app:
   ```bash
   uvicorn api:app --reload
   ```

## Environment variables

Example values are in `.env.example`.

Required:
- `DATABASE_URL`
- `IGNAV_API_KEY`

Optional:
- `APP_NAME`
- `APP_ENV`
- `SCRAPER_TIMEOUT`
- `REQUEST_DELAY`
- `LOG_LEVEL`
- `CORS_ORIGINS`
- `CURRENCY_API_URL`

## Database setup

SQLite is used for local development by default. The table is created automatically on app startup via SQLAlchemy metadata creation.

## Swagger / docs

After starting the API, open:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API endpoints

### Root and health
- `GET /`
- `GET /health`

### Flights
- `GET /api/flights/`

Supported query params:
- `origin`
- `destination`
- `departure_date`
- `max_price_inr`
- `max_stops`
- `sort` (`price_inr_asc`, `price_inr_desc`, `duration_asc`, `duration_desc`)
- `page`
- `limit`

### Scraper
- `GET /api/scraper/sources`
- `GET /api/scraper/search`
- `GET /api/scraper/search/{source}`

### Alerts
- `POST /api/alerts/`
- `GET /api/alerts/`

## Running tests

```bash
python -m pytest tests/test_health_and_flights.py -q
```

## Adding a new scraper/provider

1. Create a provider directory under `scrapers/`.
2. Inherit from `BaseScraper` in `scrapers/base_scraper.py`.
3. Implement `search()`, `fetch()`, `parse()`, and normalize the data into the shared flight structure.
4. Register the scraper in `scrapers/registry.py`.
5. Ensure it does not crash the whole orchestrator if it fails.

## Currency conversion

Currency conversion is handled by `services/currency_service.py` using the Frankfurter API. The system keeps the original price and currency, and stores `price_inr` and `exchange_rate` when conversion succeeds.

## Development vs production notes

- SQLite is fine for local development.
- For production, an environment-specific database and safer CORS configuration should be used.
- The project is intentionally incremental and easy to extend.
