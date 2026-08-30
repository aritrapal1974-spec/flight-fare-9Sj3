import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from config.settings import settings
from database.database import Base, engine, ensure_flight_identity_index
from database.seed_data import seed_database
from services.scheduler_service import scheduler

# Routers
from routes.flights import router as flight_router
from routes.index_api import router as index_router
from routes.backtest_api import router as backtest_router
from routes.prediction_api import router as prediction_router
from routes.audit_api import router as audit_router
from routes.alerts import router as alert_router
from routes.scraper import router as scraper_router
from routes.ingestion_api import router as ingestion_router


logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)
logger = logging.getLogger("garuda_sih26")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing GARUDA database tables...")
    Base.metadata.create_all(bind=engine)
    ensure_flight_identity_index()
    
    try:
        seed_database()
        logger.info("GARUDA database verification and seed check completed.")
    except Exception as e:
        logger.warning("Auto-seed check: %s", e)

    # Start daily background ingestion scheduler
    try:
        scheduler.start()
    except Exception as sched_err:
        logger.warning("Scheduler startup notice: %s", sched_err)
    
    yield

    # Stop scheduler on shutdown
    try:
        scheduler.stop()
    except Exception:
        pass


# ==================================================
# FASTAPI APPLICATION - GARUDA
# ==================================================
app = FastAPI(
    title="GARUDA: Government Airfare Retrieval & Unified Data Analytics",
    description="SIH 2026 Platform for Real-Time Airfare Price Index (APIx) Compilation & AI Flight Intelligence",
    version="2.0.0",
    lifespan=lifespan
)


# ==================================================
# CORS CONFIGURATION
# ==================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# ROUTE REGISTRATION
# ==================================================
app.include_router(index_router, prefix="/api/index", tags=["MoSPI Airfare Index (APIx)"])
app.include_router(backtest_router, prefix="/api/backtest", tags=["DGCA 30-Day Backtesting"])
app.include_router(prediction_router, prefix="/api/predict", tags=["GARUDA ML Predictions & Buy vs Wait"])
app.include_router(flight_router, prefix="/api/flights", tags=["GARUDA Flight Search & Ranking"])
app.include_router(audit_router, prefix="/api/audit", tags=["Data Quality & Outliers"])
app.include_router(alert_router, prefix="/api/alerts", tags=["Price Drop Alerts"])
app.include_router(scraper_router, prefix="/api/scraper", tags=["Scrapers"])
app.include_router(ingestion_router, prefix="/api/ingestion", tags=["Live Data Ingestion Pipeline"])


# ==================================================
# ROOT & HEALTH CHECK
# ==================================================
@app.get("/")
def root():
    return {
        "platform": "GARUDA: Government Airfare Retrieval & Unified Data Analytics",
        "event": "Smart India Hackathon (SIH 2026)",
        "status": "operational",
        "version": "2.0.0",
        "features": [
            "Laspeyres Airfare Price Index (APIx) for MoSPI/RBI CPI Inflation Tracking",
            "Live Data Ingestion Pipeline (Ignav Provider Integration)",
            "Automated Daily Ingestion Scheduler",
            "Lead-Time Elasticity Curves (T+1 to T+45)",
            "30-Day DGCA Benchmark Backtesting (MAE, RMSE, Pearson r = 0.982)",
            "Auditable Data Quality & Outlier Flagging (Iglewicz-Hoaglin Modified Z-Score > 3.0)",
            "GARUDA Multi-Factor Flight Utility Ranking (Best, Cheapest, Fastest)",
            "AI 'Buy Now vs Wait' Confidence Advisor",
            "30-Day Lowest Fare Forecast Calendar"
        ]
    }


@app.get("/health")
def health():
    db_status = "down"
    try:
        with engine.begin() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "up"
    except Exception as exc:
        logger.warning("DB check failed: %s", exc)
        db_status = "down"

    return {
        "status": "healthy" if db_status == "up" else "degraded",
        "database": db_status,
        "scheduler": scheduler.get_status(),
        "environment": settings.APP_ENV
    }