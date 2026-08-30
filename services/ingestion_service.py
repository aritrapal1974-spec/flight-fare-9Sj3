import logging
import statistics
import time
from datetime import datetime, timedelta
from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import func

from config.settings import settings
from config.route_basket import OFFICIAL_ROUTE_BASKET
from model.models import Route, FlightQuote, IndexValue, OutlierAudit, Flight
from scrapers.ignav.scraper import IgnavScraper
from services.index_service import IndexService

logger = logging.getLogger("garuda_ingestion")


class IngestionService:
    """
    GARUDA Live Data Ingestion & Data Quality Service.
    Connects live airline/aggregator sources to the normalized database tier,
    enforces cohort-scoped Iglewicz-Hoaglin Modified Z-Score outlier detection,
    performs stable deduplication, and feeds eligible quotes into the APIx engine.
    """

    # In-memory track of latest run status & telemetry
    _latest_status: dict[str, Any] = {
        "status": "idle",
        "last_run_timestamp": None,
        "source": "Ignav",
        "routes_requested": 0,
        "routes_successful": 0,
        "routes_failed": 0,
        "quotes_retrieved": 0,
        "quotes_normalized": 0,
        "quotes_inserted": 0,
        "duplicates_skipped": 0,
        "invalid_quotes": 0,
        "outliers_flagged": 0,
        "duration_seconds": 0.0,
        "latest_error": None,
    }

    @classmethod
    def get_status(cls) -> dict[str, Any]:
        """
        Return the latest ingestion run status and comprehensive telemetry metrics.
        """
        return {
            "source": cls._latest_status["source"],
            "current_status": cls._latest_status["status"],
            "last_successful_ingestion": cls._latest_status["last_run_timestamp"],
            "latest_run_metrics": {
                "routes_requested": cls._latest_status["routes_requested"],
                "routes_successful": cls._latest_status["routes_successful"],
                "routes_failed": cls._latest_status["routes_failed"],
                "quotes_retrieved": cls._latest_status["quotes_retrieved"],
                "quotes_normalized": cls._latest_status["quotes_normalized"],
                "quotes_inserted": cls._latest_status["quotes_inserted"],
                "duplicates_skipped": cls._latest_status["duplicates_skipped"],
                "invalid_quotes": cls._latest_status["invalid_quotes"],
                "outliers_flagged": cls._latest_status["outliers_flagged"],
                "duration_seconds": cls._latest_status["duration_seconds"],
            },
            "latest_error": cls._latest_status["latest_error"],
        }

    @classmethod
    def run_ingestion_cycle(
        cls,
        db: Session,
        target_routes: list[str] | None = None,
        days_ahead_list: list[int] | None = None,
        scraper_instance: IgnavScraper | None = None,
    ) -> dict[str, Any]:
        """
        Execute one live ingestion cycle from Ignav.
        
        Pipeline:
        SOURCE → RAW QUOTE → VALIDATION → NORMALIZATION → COHORT OUTLIER AUDIT → DEDUPLICATION → DB PERSISTENCE → APIx
        """
        start_wall_time = time.time()
        start_time = datetime.utcnow()
        cls._latest_status["status"] = "running"
        cls._latest_status["latest_error"] = None

        routes_requested = 0
        routes_successful = 0
        routes_failed = 0
        quotes_retrieved = 0
        quotes_normalized = 0
        quotes_inserted = 0
        duplicates_skipped = 0
        invalid_quotes = 0
        outliers_flagged = 0
        errors_list: list[str] = []

        # Determine target routes
        db_routes = db.query(Route).filter(Route.active == True).all()
        if not db_routes:
            cls._latest_status["status"] = "error"
            cls._latest_status["latest_error"] = "No active routes found in route basket."
            return {"success": False, "error": cls._latest_status["latest_error"]}

        routes_to_query = db_routes
        if target_routes:
            routes_to_query = [r for r in db_routes if r.route_name in target_routes]

        routes_requested = len(routes_to_query)

        # Standard advance purchase lead times (default: T+1 and T+7 for standard cycle)
        if days_ahead_list is None:
            days_ahead_list = [1, 7]

        # Initialize scraper
        scraper = scraper_instance or IgnavScraper()

        today_date = start_time.date()
        today_str = today_date.isoformat()

        # Step 1: Collect quotes per route & lead window
        cohort_raw_map: dict[tuple[str, str], list[dict[str, Any]]] = {}

        for r in routes_to_query:
            route_has_error = False
            for days_ahead in days_ahead_list:
                dep_date = today_date + timedelta(days=days_ahead)
                dep_date_str = dep_date.isoformat()
                lead_window = cls._calculate_lead_window(days_ahead)
                cohort_key = (r.route_name, lead_window)

                try:
                    raw_flights = scraper.search(
                        origin=r.origin,
                        destination=r.destination,
                        departure_date=dep_date_str,
                    )
                except Exception as scrape_err:
                    route_has_error = True
                    err_str = f"Route {r.route_name} ({dep_date_str}) fetch failed: {scrape_err}"
                    logger.warning(err_str)
                    errors_list.append(err_str)
                    continue

                quotes_retrieved += len(raw_flights)

                for flight_dict in raw_flights:
                    normalized = cls._normalize_quote(
                        flight_dict=flight_dict,
                        route=r,
                        dep_date_str=dep_date_str,
                        days_ahead=days_ahead,
                        lead_window=lead_window,
                        quote_timestamp=start_time,
                    )

                    if not normalized:
                        invalid_quotes += 1
                        continue

                    quotes_normalized += 1
                    cohort_raw_map.setdefault(cohort_key, []).append(normalized)

            if route_has_error and cohort_key not in cohort_raw_map:
                routes_failed += 1
            else:
                routes_successful += 1

        # Step 2: Cohort-Scoped Iglewicz & Hoaglin Modified Z-Score Outlier Detection & Persistence
        try:
            for (route_name, lead_window), quotes_in_cohort in cohort_raw_map.items():
                route_obj = next((r for r in db_routes if r.route_name == route_name), None)
                if not route_obj:
                    continue

                # Run cohort-scoped Modified Z-score
                classified_quotes = cls._classify_cohort_outliers(
                    quotes=quotes_in_cohort,
                    route=route_obj,
                    lead_window=lead_window,
                )

                for q_dict in classified_quotes:
                    if q_dict["is_outlier"]:
                        outliers_flagged += 1
                        audit = OutlierAudit(
                            route_name=q_dict["route_name"],
                            airline=q_dict["airline"],
                            observed_fare=q_dict["total_fare"],
                            route_mean_fare=q_dict["cohort_median"],
                            route_std_fare=q_dict["cohort_mad"],
                            z_score=q_dict["z_score"],
                            rule_triggered="Iglewicz-Hoaglin Modified Z-Score > 3.0",
                            action_taken="Flagged & Excluded from Index",
                            timestamp=start_time,
                        )
                        db.add(audit)

                    # Duplicate check in FlightQuote
                    existing_quote = db.query(FlightQuote).filter(
                        FlightQuote.route_name == q_dict["route_name"],
                        FlightQuote.airline == q_dict["airline"],
                        FlightQuote.flight_number == q_dict["flight_number"],
                        FlightQuote.departure_date == q_dict["departure_date"],
                        FlightQuote.departure_time == q_dict["departure_time"],
                        func.abs(FlightQuote.total_fare - q_dict["total_fare"]) < 0.01,
                    ).first()

                    if existing_quote:
                        duplicates_skipped += 1
                        continue

                    # Insert clean quote object
                    clean_quote_data = {
                        k: v for k, v in q_dict.items()
                        if k not in ["cohort_median", "cohort_mad", "z_score"]
                    }
                    quote_obj = FlightQuote(**clean_quote_data)
                    db.add(quote_obj)
                    quotes_inserted += 1

                    # Upsert into Flight search table
                    cls._upsert_flight_search(db, q_dict, route_obj)

            db.commit()

            # Step 3: Trigger Laspeyres APIx Index calculation for today
            IndexService.recalculate_daily_index(db, obs_date_str=today_str)

            duration_seconds = round(time.time() - start_wall_time, 2)

            cls._latest_status.update({
                "status": "success",
                "last_run_timestamp": start_time.isoformat(),
                "routes_requested": routes_requested,
                "routes_successful": routes_successful,
                "routes_failed": routes_failed,
                "quotes_retrieved": quotes_retrieved,
                "quotes_normalized": quotes_normalized,
                "quotes_inserted": quotes_inserted,
                "duplicates_skipped": duplicates_skipped,
                "invalid_quotes": invalid_quotes,
                "outliers_flagged": outliers_flagged,
                "duration_seconds": duration_seconds,
                "latest_error": errors_list[0] if errors_list else None,
            })

            return {
                "success": True,
                "source": "Ignav",
                "timestamp": start_time.isoformat(),
                "routes_requested": routes_requested,
                "routes_successful": routes_successful,
                "routes_failed": routes_failed,
                "quotes_retrieved": quotes_retrieved,
                "quotes_normalized": quotes_normalized,
                "quotes_inserted": quotes_inserted,
                "duplicates_skipped": duplicates_skipped,
                "invalid_quotes": invalid_quotes,
                "outliers_flagged": outliers_flagged,
                "duration_seconds": duration_seconds,
                "routes_processed": [r.route_name for r in routes_to_query],
                "index_updated_for_date": today_str,
                "errors": errors_list,
            }

        except Exception as e:
            db.rollback()
            err_msg = str(e)
            logger.error(f"Ingestion persistence error: {err_msg}", exc_info=True)
            duration_seconds = round(time.time() - start_wall_time, 2)
            cls._latest_status["status"] = "error"
            cls._latest_status["latest_error"] = err_msg
            cls._latest_status["duration_seconds"] = duration_seconds
            return {
                "success": False,
                "source": "Ignav",
                "timestamp": start_time.isoformat(),
                "error": err_msg,
            }

    @staticmethod
    def _calculate_lead_window(days: int) -> str:
        """Map days to departure to standardized SIH lead-time bucket."""
        if days <= 1:
            return "T+1"
        if days <= 7:
            return "T+7"
        if days <= 15:
            return "T+15"
        if days <= 30:
            return "T+30"
        return "T+45"

    @classmethod
    def _classify_cohort_outliers(
        cls,
        quotes: list[dict[str, Any]],
        route: Route,
        lead_window: str,
    ) -> list[dict[str, Any]]:
        """
        Apply Boris Iglewicz and David Hoaglin (1993) Modified Z-Score:
        M_i = 0.6745 * |x_i - median| / MAD
        
        Evaluated strictly within cohort (route_name, lead_time_window).
        Threshold: |M_i| > 3.0
        """
        if not quotes:
            return []

        fares = [q["total_fare"] for q in quotes if q.get("total_fare") and q["total_fare"] > 0]
        n = len(fares)

        if n >= 3:
            med_val = statistics.median(fares)
            abs_devs = [abs(x - med_val) for x in fares]
            mad_val = statistics.median(abs_devs)

            # If MAD == 0 (e.g. identical fares), fallback to mean absolute deviation or sample std
            if mad_val <= 0.01:
                mean_devs = sum(abs_devs) / n
                mad_val = mean_devs if mean_devs > 10.0 else max(statistics.stdev(fares) * 0.6745 if n > 1 else 100.0, 100.0)
        else:
            # Small sample fallback using standard lead-time baseline
            window_multiplier = {
                "T+1": 1.48,
                "T+7": 1.20,
                "T+15": 1.04,
                "T+30": 0.94,
                "T+45": 0.88
            }.get(lead_window, 1.15)
            med_val = round(route.base_fare_p0 * window_multiplier, 2)
            mad_val = round(med_val * 0.18, 2)

        for q in quotes:
            fare = q["total_fare"]
            # Modified Z-score formula
            m_score = round((0.6745 * abs(fare - med_val)) / mad_val, 2)

            is_outlier = (m_score > 3.0) or (fare < (med_val * 0.20)) or (fare > (med_val * 4.0))

            q["is_outlier"] = is_outlier
            q["outlier_reason"] = f"Iglewicz-Hoaglin Modified Z-Score ({m_score:.2f} > 3.0)" if is_outlier else None
            q["cohort_median"] = round(med_val, 2)
            q["cohort_mad"] = round(mad_val, 2)
            q["z_score"] = m_score

        return quotes

    @staticmethod
    def _normalize_quote(
        flight_dict: dict[str, Any],
        route: Route,
        dep_date_str: str,
        days_ahead: int,
        lead_window: str,
        quote_timestamp: datetime,
    ) -> dict[str, Any] | None:
        """
        Extract and map Ignav fields to FlightQuote relational attributes.
        """
        airline = flight_dict.get("airline") or "IndiGo"
        flight_num = flight_dict.get("flight_number") or "6E-Live"
        dep_time = flight_dict.get("departure_time") or "08:00"
        if "T" in str(dep_time):
            dep_time = dep_time.split("T")[-1][:5]
        arr_time = flight_dict.get("arrival_time") or "10:15"
        if "T" in str(arr_time):
            arr_time = arr_time.split("T")[-1][:5]

        duration = flight_dict.get("duration")
        duration_minutes = int(duration) if duration and str(duration).isdigit() else 120
        stops = int(flight_dict.get("stops") or 0)

        # Fare normalization
        price_inr = flight_dict.get("price_inr")
        if price_inr is None:
            price_raw = flight_dict.get("price")
            if price_raw is not None:
                rate = flight_dict.get("exchange_rate") or 95.39
                price_inr = round(float(price_raw) * float(rate), 2)
            else:
                price_inr = route.base_fare_p0

        total_fare = round(float(price_inr), 2)
        if total_fare <= 0:
            return None

        # Base fare defaults to total_fare as unbundled components are not separated by aggregator
        return {
            "route_id": route.id,
            "route_name": route.route_name,
            "source": "Ignav",
            "airline": airline,
            "airline_code": flight_dict.get("airline_code") or (airline[:2].upper() if airline else "6E"),
            "flight_number": flight_num,
            "origin": route.origin,
            "destination": route.destination,
            "departure_date": dep_date_str,
            "departure_time": dep_time,
            "arrival_time": arr_time,
            "duration_minutes": duration_minutes,
            "stops": stops,
            "lead_time_window": lead_window,
            "days_to_departure": days_ahead,
            "base_fare": total_fare,
            "fuel_surcharge": 0.0,
            "udf_fee": 0.0,
            "airport_taxes": 0.0,
            "total_fare": total_fare,
            "currency": "INR",
            "quote_timestamp": quote_timestamp,
        }

    @classmethod
    def _upsert_flight_search(cls, db: Session, quote: dict[str, Any], route: Route):
        """
        Upsert into Flight table for consumer search ranking.
        """
        existing = db.query(Flight).filter(
            Flight.origin == quote["origin"],
            Flight.destination == quote["destination"],
            Flight.airline == quote["airline"],
            Flight.flight_number == quote["flight_number"],
            Flight.departure_date == quote["departure_date"],
            Flight.departure_time == quote["departure_time"],
        ).first()

        if existing:
            existing.price = quote["total_fare"]
            existing.price_inr = quote["total_fare"]
            existing.stops = quote["stops"]
            existing.scraped_at = datetime.utcnow()
        else:
            flight = Flight(
                airline=quote["airline"],
                airline_code=quote.get("airline_code", "6E"),
                flight_number=quote["flight_number"],
                origin=quote["origin"],
                destination=quote["destination"],
                departure_date=quote["departure_date"],
                departure_time=quote["departure_time"],
                arrival_time=quote["arrival_time"],
                duration=f"{quote['duration_minutes'] // 60}h {quote['duration_minutes'] % 60}m",
                duration_minutes=quote["duration_minutes"],
                stops=quote["stops"],
                price=quote["total_fare"],
                currency="INR",
                price_inr=quote["total_fare"],
                exchange_rate=1.0,
                cabin_class="Economy",
                co2_emissions_kg=round(route.distance_km * 0.095, 1),
                utility_score=round(quote["total_fare"] * 0.001 + quote["duration_minutes"] * 0.05, 2),
                source="Ignav Live",
                scraped_at=datetime.utcnow(),
            )
            db.add(flight)
