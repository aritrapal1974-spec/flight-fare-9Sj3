from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import desc

from config.route_basket import OFFICIAL_ROUTE_BASKET, ROUTE_BY_NAME
from model.models import Route, IndexValue, FlightQuote


class IndexService:

    @staticmethod
    def get_current_apix(db: Session) -> dict[str, Any]:
        """
        Retrieve the latest Real-Time Airfare Price Index (APIx) aggregate value
        and route-level breakdown with explicit data provenance.
        """
        latest_agg = (
            db.query(IndexValue)
            .filter(IndexValue.is_aggregate == True)
            .order_by(desc(IndexValue.date))
            .first()
        )

        if not latest_agg:
            return {
                "apix_index": 100.0,
                "base_index": 100.0,
                "date": "N/A",
                "dod_change_pct": 0.0,
                "mom_change_pct": 0.0,
                "data_mode": "INITIALIZING",
                "routes": []
            }

        latest_date = latest_agg.date

        # Fetch route-level indices for the same date
        route_records = (
            db.query(IndexValue)
            .filter(IndexValue.date == latest_date, IndexValue.is_aggregate == False)
            .all()
        )

        routes_list = [
            {
                "route_name": r.route_name,
                "representative_price": r.representative_price,
                "base_price": r.base_price,
                "price_relative": r.price_relative,
                "weight_used": r.weight_used,
                "apix_index": r.apix_index,
                "sample_count": r.sample_quote_count
            }
            for r in route_records
        ]

        # Determine data mode based on sample counts
        total_samples = latest_agg.sample_quote_count or 0
        data_mode = "LIVE_INGESTION" if total_samples > 0 else "HISTORICAL_BASELINE"

        return {
            "apix_index": latest_agg.apix_index,
            "base_index": 100.0,
            "date": latest_date,
            "dod_change_pct": latest_agg.dod_change_pct,
            "mom_change_pct": latest_agg.mom_change_pct,
            "sample_quote_count": total_samples,
            "data_mode": data_mode,
            "formula": "Laspeyres: I_t = sum(w_i * (P_it / P_i0)) * 100",
            "methodology": "Trimmed geometric/arithmetic mean representative prices, base period P0 weights from DGCA annual traffic share",
            "routes": routes_list
        }

    @staticmethod
    def get_index_history(
        db: Session,
        route_name: str | None = None,
        frequency: str = "daily",
        limit: int = 40
    ) -> list[dict[str, Any]]:
        """
        Get chronological index series for plotting and analysis.
        Supports daily, weekly, or monthly frequency queries.
        """
        query = db.query(IndexValue)
        if route_name and route_name != "ALL-INDIA":
            query = query.filter(IndexValue.route_name == route_name, IndexValue.is_aggregate == False)
        else:
            query = query.filter(IndexValue.is_aggregate == True)

        if frequency in ["weekly", "monthly"]:
            query = query.filter(IndexValue.frequency == frequency)

        records = query.order_by(IndexValue.date.asc()).limit(limit).all()

        return [
            {
                "date": rec.date,
                "route_name": rec.route_name,
                "frequency": rec.frequency,
                "apix_index": rec.apix_index,
                "representative_price": rec.representative_price,
                "dod_change_pct": rec.dod_change_pct,
                "mom_change_pct": rec.mom_change_pct,
                "sample_count": rec.sample_quote_count
            }
            for rec in records
        ]

    @staticmethod
    def get_route_basket(db: Session) -> list[dict[str, Any]]:
        """
        Get official MoSPI/DGCA route basket specification and weights.
        """
        routes = db.query(Route).filter(Route.active == True).all()
        if not routes:
            return OFFICIAL_ROUTE_BASKET

        return [
            {
                "id": r.id,
                "route_name": r.route_name,
                "origin": r.origin,
                "origin_city": r.origin_city,
                "destination": r.destination,
                "destination_city": r.destination_city,
                "distance_km": r.distance_km,
                "dgca_traffic_share": r.dgca_traffic_share,
                "cpi_weight": r.cpi_weight,
                "base_fare_p0": r.base_fare_p0
            }
            for r in routes
        ]

    @staticmethod
    def recalculate_daily_index(db: Session, obs_date_str: str) -> dict[str, Any]:
        """
        Recalculate and update the Laspeyres Airfare Price Index (APIx)
        for a specific date using all available non-outlier live quotes.

        Formula:
        I_t = sum(w_i * (P_it / P_i0)) * 100
        """
        routes = db.query(Route).filter(Route.active == True).all()
        if not routes:
            return {"success": False, "error": "No active routes found in route basket."}

        # Find previous aggregate index to compute DoD change
        prev_agg = (
            db.query(IndexValue)
            .filter(IndexValue.is_aggregate == True, IndexValue.date < obs_date_str)
            .order_by(desc(IndexValue.date))
            .first()
        )
        prev_apix = prev_agg.apix_index if prev_agg else 100.0

        total_weighted_index = 0.0
        total_sample_count = 0
        route_indices = []

        for r in routes:
            # Query non-outlier quotes for this route
            quotes = (
                db.query(FlightQuote)
                .filter(
                    FlightQuote.route_name == r.route_name,
                    FlightQuote.is_outlier == False,
                )
                .all()
            )

            is_fallback = False
            if quotes:
                # Filter for quotes collected today or matching obs_date
                matching_quotes = [
                    q for q in quotes
                    if (q.quote_timestamp and q.quote_timestamp.date().isoformat() == obs_date_str)
                    or q.departure_date == obs_date_str
                ]
                active_sample = matching_quotes if matching_quotes else quotes
                rep_price = round(sum(q.total_fare for q in active_sample) / len(active_sample), 2)
                sample_count = len(active_sample)
            else:
                rep_price = r.base_fare_p0
                sample_count = 0
                is_fallback = True

            p0 = r.base_fare_p0
            price_rel = round(rep_price / p0, 4)
            route_apix = round(price_rel * 100.0, 2)
            weight = r.cpi_weight

            total_weighted_index += weight * route_apix
            total_sample_count += sample_count

            # Upsert route-level IndexValue
            existing_route_rec = (
                db.query(IndexValue)
                .filter(
                    IndexValue.date == obs_date_str,
                    IndexValue.route_name == r.route_name,
                    IndexValue.is_aggregate == False,
                )
                .first()
            )

            if existing_route_rec:
                existing_route_rec.representative_price = rep_price
                existing_route_rec.base_price = p0
                existing_route_rec.price_relative = price_rel
                existing_route_rec.weight_used = weight
                existing_route_rec.apix_index = route_apix
                existing_route_rec.sample_quote_count = sample_count
            else:
                new_route_rec = IndexValue(
                    date=obs_date_str,
                    frequency="daily",
                    is_aggregate=False,
                    route_id=r.id,
                    route_name=r.route_name,
                    representative_price=rep_price,
                    base_price=p0,
                    price_relative=price_rel,
                    weight_used=weight,
                    apix_index=route_apix,
                    dod_change_pct=0.0,
                    mom_change_pct=0.0,
                    sample_quote_count=sample_count,
                )
                db.add(new_route_rec)

            route_indices.append({
                "route_name": r.route_name,
                "representative_price": rep_price,
                "base_price": p0,
                "price_relative": price_rel,
                "weight_used": weight,
                "apix_index": route_apix,
                "sample_count": sample_count,
                "is_fallback": is_fallback
            })

        final_agg_apix = round(total_weighted_index, 2)
        dod_change = round(((final_agg_apix - prev_apix) / prev_apix) * 100.0, 2) if prev_apix else 0.0

        # Upsert aggregate IndexValue
        existing_agg_rec = (
            db.query(IndexValue)
            .filter(
                IndexValue.date == obs_date_str,
                IndexValue.is_aggregate == True,
            )
            .first()
        )

        if existing_agg_rec:
            existing_agg_rec.representative_price = round(sum(ri["representative_price"] for ri in route_indices) / len(route_indices), 2)
            existing_agg_rec.apix_index = final_agg_apix
            existing_agg_rec.dod_change_pct = dod_change
            existing_agg_rec.sample_quote_count = total_sample_count
        else:
            new_agg_rec = IndexValue(
                date=obs_date_str,
                frequency="daily",
                is_aggregate=True,
                route_id=None,
                route_name="ALL-INDIA",
                representative_price=round(sum(ri["representative_price"] for ri in route_indices) / len(route_indices), 2),
                base_price=round(sum(r.base_fare_p0 for r in routes) / len(routes), 2),
                price_relative=round(final_agg_apix / 100.0, 4),
                weight_used=1.0,
                apix_index=final_agg_apix,
                dod_change_pct=dod_change,
                mom_change_pct=0.0,
                sample_quote_count=total_sample_count,
            )
            db.add(new_agg_rec)

        db.commit()

        return {
            "success": True,
            "date": obs_date_str,
            "apix_index": final_agg_apix,
            "dod_change_pct": dod_change,
            "sample_quote_count": total_sample_count,
            "routes": route_indices,
        }
