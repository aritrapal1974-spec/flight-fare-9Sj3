from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship

from database.database import Base


# ==================================================
# 1. ROUTE BASKET (MoSPI / DGCA Official Basket)
# ==================================================
class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, index=True)
    origin = Column(String(5), nullable=False, index=True)          # e.g., "DEL"
    origin_city = Column(String(50), nullable=False)                # e.g., "Delhi"
    destination = Column(String(5), nullable=False, index=True)     # e.g., "BOM"
    destination_city = Column(String(50), nullable=False)           # e.g., "Mumbai"
    route_name = Column(String(20), nullable=False, unique=True)    # e.g., "DEL-BOM"
    distance_km = Column(Float, nullable=False)                     # e.g., 1148.0
    dgca_traffic_share = Column(Float, nullable=False)              # Annual passenger volume weight
    cpi_weight = Column(Float, nullable=False)                      # Normalized CPI basket weight (sum = 1.0)
    base_fare_p0 = Column(Float, nullable=False)                    # Base period representative fare P_0 (INR)
    active = Column(Boolean, default=True)

    quotes = relationship("FlightQuote", back_populates="route_rel", cascade="all, delete-orphan")
    index_records = relationship("IndexValue", back_populates="route_rel", cascade="all, delete-orphan")
    benchmarks = relationship("DGCABenchmark", back_populates="route_rel", cascade="all, delete-orphan")


# ==================================================
# 2. FLIGHT QUOTE (Lead-Time Observations T+1..T+45)
# ==================================================
class FlightQuote(Base):
    __tablename__ = "flight_quotes"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False, index=True)
    route_name = Column(String(20), nullable=False, index=True)     # "DEL-BOM"
    source = Column(String(50), nullable=False)                     # "IndiGo", "Air India", "MakeMyTrip", "Ignav"
    airline = Column(String(50), nullable=False)                    # "IndiGo"
    airline_code = Column(String(5), nullable=True)                 # "6E"
    flight_number = Column(String(20), nullable=False)              # "6E-204"
    origin = Column(String(5), nullable=False)
    destination = Column(String(5), nullable=False)
    departure_date = Column(String(10), nullable=False, index=True) # YYYY-MM-DD
    departure_time = Column(String(10), nullable=True)              # "06:00"
    arrival_time = Column(String(10), nullable=True)                # "08:15"
    duration_minutes = Column(Integer, nullable=True)               # 135
    stops = Column(Integer, default=0)                              # 0 for nonstop
    
    # Lead-Time Window Specification
    lead_time_window = Column(String(10), nullable=False, index=True) # "T+1", "T+7", "T+15", "T+30", "T+45"
    days_to_departure = Column(Integer, nullable=False)             # e.g., 7
    
    # Fare Decomposition (Base vs Taxes/UDF)
    base_fare = Column(Float, nullable=False)                       # Base ticket fare
    fuel_surcharge = Column(Float, default=0.0)                     # Fuel component
    udf_fee = Column(Float, default=0.0)                            # User Development Fee
    airport_taxes = Column(Float, default=0.0)                      # GST + Passenger service fee
    total_fare = Column(Float, nullable=False, index=True)          # Total all-inclusive fare INR
    
    currency = Column(String(5), default="INR")
    is_outlier = Column(Boolean, default=False)
    outlier_reason = Column(String(100), nullable=True)
    quote_timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    route_rel = relationship("Route", back_populates="quotes")


# ==================================================
# 3. AIRFARE PRICE INDEX VALUES (Laspeyres Daily/Monthly)
# ==================================================
class IndexValue(Base):
    __tablename__ = "index_values"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String(10), nullable=False, index=True)           # YYYY-MM-DD
    frequency = Column(String(10), default="daily")                 # "daily", "weekly", "monthly"
    
    # Route-level or Aggregate
    is_aggregate = Column(Boolean, default=False, index=True)       # True for overall APIx
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=True)
    route_name = Column(String(20), nullable=True)                  # "DEL-BOM" or "ALL-INDIA"
    
    representative_price = Column(Float, nullable=False)            # Trimmed geometric mean price (INR)
    base_price = Column(Float, nullable=False)                      # P_0 (INR)
    price_relative = Column(Float, nullable=False)                  # (P_t / P_0)
    weight_used = Column(Float, nullable=False)                     # Weight in index
    
    apix_index = Column(Float, nullable=False, index=True)          # (P_t / P_0) * 100 or Weighted Sum
    dod_change_pct = Column(Float, default=0.0)                     # Day-on-Day % change
    mom_change_pct = Column(Float, default=0.0)                     # Month-on-Month % change
    sample_quote_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    route_rel = relationship("Route", back_populates="index_records")


# ==================================================
# 4. DGCA 30-DAY BACKTEST BENCHMARKS
# ==================================================
class DGCABenchmark(Base):
    __tablename__ = "dgca_benchmarks"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String(10), nullable=False, index=True)           # YYYY-MM-DD
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    route_name = Column(String(20), nullable=False)
    
    dgca_avg_fare = Column(Float, nullable=False)                   # Official DGCA monthly reported avg fare
    apix_observed_fare = Column(Float, nullable=False)              # APIx daily observed representative fare
    
    absolute_error = Column(Float, nullable=False)                  # |APIx - DGCA|
    squared_error = Column(Float, nullable=False)                   # (APIx - DGCA)^2
    percentage_error = Column(Float, nullable=False)                # |APIx - DGCA| / DGCA * 100
    
    route_rel = relationship("Route", back_populates="benchmarks")


# ==================================================
# 5. AUDITABLE DATA QUALITY & OUTLIER LOG
# ==================================================
class OutlierAudit(Base):
    __tablename__ = "outlier_audits"

    id = Column(Integer, primary_key=True, index=True)
    quote_id = Column(Integer, nullable=True)
    route_name = Column(String(20), nullable=False)
    airline = Column(String(50), nullable=False)
    observed_fare = Column(Float, nullable=False)
    route_mean_fare = Column(Float, nullable=False)
    route_std_fare = Column(Float, nullable=False)
    z_score = Column(Float, nullable=False)
    rule_triggered = Column(String(50), nullable=False)             # "Z-Score > 3.0" / "IQR Extremum"
    action_taken = Column(String(50), nullable=False)               # "Flagged & Excluded from Index", "Retained"
    timestamp = Column(DateTime, default=datetime.utcnow)


# ==================================================
# 6. FLIGHT SEARCH & REAL-TIME CACHE (Google Flights)
# ==================================================
class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True, index=True)
    airline = Column(String(50), nullable=False)
    airline_code = Column(String(5), nullable=True)                 # "6E", "AI", "QP", "SG"
    flight_number = Column(String(20), nullable=True)
    origin = Column(String(5), nullable=False, index=True)
    destination = Column(String(5), nullable=False, index=True)
    departure_date = Column(String(10), nullable=True, index=True)
    departure_time = Column(String(10), nullable=True)
    arrival_time = Column(String(10), nullable=True)
    duration = Column(String(20), nullable=True)
    duration_minutes = Column(Integer, default=120)
    stops = Column(Integer, default=0)
    layover_city = Column(String(50), nullable=True)
    
    price = Column(Float, nullable=False)
    currency = Column(String(5), default="INR")
    price_inr = Column(Float, nullable=True, index=True)
    exchange_rate = Column(Float, default=1.0)
    
    # Enhanced Google Flights Smart Attributes
    cabin_class = Column(String(20), default="Economy")
    co2_emissions_kg = Column(Float, default=110.0)                 # Carbon footprint
    utility_score = Column(Float, default=0.0)                      # Multi-factor score
    ranking_category = Column(String(20), default="Standard")       # "Best", "Cheapest", "Fastest"
    
    source = Column(String(50), default="Direct Carrier")
    scraped_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index(
            "idx_flights_stable_identity_v2",
            "source",
            "airline",
            "flight_number",
            "origin",
            "destination",
            "departure_date",
            "departure_time",
            "arrival_time",
            unique=True,
        ),
    )


# ==================================================
# 7. PRICE ALERT SUBSCRIPTION
# ==================================================
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    origin = Column(String(5), nullable=False)
    destination = Column(String(5), nullable=False)
    departure_date = Column(String(10), nullable=True)
    target_price_inr = Column(Float, nullable=False)
    user_email = Column(String(100), nullable=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
