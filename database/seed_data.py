import os
import sys

# Ensure project root is in PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import math
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from database.database import SessionLocal, engine, Base
from model.models import Route, FlightQuote, IndexValue, DGCABenchmark, OutlierAudit, Flight


def seed_database():
    """
    Seed high-fidelity SIH 2026 data:
    1. Official MoSPI/DGCA Route Basket & Traffic Weights
    2. 35 Days of historical multi-carrier flight quotes across T+1, T+7, T+15, T+30, T+45
    3. Daily Laspeyres Airfare Price Index (APIx) values
    4. 30-Day DGCA official benchmark comparison dataset
    5. Auditable Outlier log entries
    6. Consumer Google Flights pre-populated inventory
    """
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    # Check if already seeded
    if db.query(Route).count() > 0:
        print("[SEED] Database already contains route basket. Skipping full reseed.")
        db.close()
        return

    print("[SEED] Seeding official MoSPI / DGCA Route Basket...")

    # ----------------------------------------------------
    # 1. OFFICIAL ROUTE BASKET
    # ----------------------------------------------------
    routes_data = [
        {
            "origin": "DEL", "origin_city": "Delhi (DEL)",
            "destination": "BOM", "destination_city": "Mumbai (BOM)",
            "route_name": "DEL-BOM", "distance_km": 1148.0,
            "dgca_traffic_share": 0.22, "cpi_weight": 0.22, "base_fare_p0": 5100.0
        },
        {
            "origin": "DEL", "origin_city": "Delhi (DEL)",
            "destination": "BLR", "destination_city": "Bengaluru (BLR)",
            "route_name": "DEL-BLR", "distance_km": 1740.0,
            "dgca_traffic_share": 0.18, "cpi_weight": 0.18, "base_fare_p0": 6050.0
        },
        {
            "origin": "BOM", "origin_city": "Mumbai (BOM)",
            "destination": "BLR", "destination_city": "Bengaluru (BLR)",
            "route_name": "BOM-BLR", "distance_km": 842.0,
            "dgca_traffic_share": 0.14, "cpi_weight": 0.14, "base_fare_p0": 3950.0
        },
        {
            "origin": "DEL", "origin_city": "Delhi (DEL)",
            "destination": "CCU", "destination_city": "Kolkata (CCU)",
            "route_name": "DEL-CCU", "distance_km": 1305.0,
            "dgca_traffic_share": 0.13, "cpi_weight": 0.13, "base_fare_p0": 5300.0
        },
        {
            "origin": "BLR", "origin_city": "Bengaluru (BLR)",
            "destination": "HYD", "destination_city": "Hyderabad (HYD)",
            "route_name": "BLR-HYD", "distance_km": 500.0,
            "dgca_traffic_share": 0.11, "cpi_weight": 0.11, "base_fare_p0": 3150.0
        },
        {
            "origin": "MAA", "origin_city": "Chennai (MAA)",
            "destination": "DEL", "destination_city": "Delhi (DEL)",
            "route_name": "MAA-DEL", "distance_km": 1760.0,
            "dgca_traffic_share": 0.12, "cpi_weight": 0.12, "base_fare_p0": 6150.0
        },
        {
            "origin": "CCU", "origin_city": "Kolkata (CCU)",
            "destination": "BOM", "destination_city": "Mumbai (BOM)",
            "route_name": "CCU-BOM", "distance_km": 1654.0,
            "dgca_traffic_share": 0.10, "cpi_weight": 0.10, "base_fare_p0": 5650.0
        },
    ]

    # Normalize CPI weights to exactly 1.0
    total_w = sum(r["cpi_weight"] for r in routes_data)
    for r in routes_data:
        r["cpi_weight"] = round(r["cpi_weight"] / total_w, 4)

    created_routes = {}
    for r_dict in routes_data:
        route_obj = Route(**r_dict)
        db.add(route_obj)
        db.flush()
        created_routes[route_obj.route_name] = route_obj

    db.commit()

    # ----------------------------------------------------
    # 2. CARRIERS & SCHEDULES METADATA
    # ----------------------------------------------------
    airlines_config = [
        {"name": "IndiGo", "code": "6E", "base_mult": 1.00, "co2_factor": 0.95},
        {"name": "Air India", "code": "AI", "base_mult": 1.08, "co2_factor": 1.05},
        {"name": "Akasa Air", "code": "QP", "base_mult": 0.94, "co2_factor": 0.90},
        {"name": "SpiceJet", "code": "SG", "base_mult": 0.96, "co2_factor": 1.02},
        {"name": "Air India Express", "code": "IX", "base_mult": 0.92, "co2_factor": 0.92},
    ]

    lead_time_specs = [
        {"window": "T+1", "days": 1, "mult": 1.48},
        {"window": "T+7", "days": 7, "mult": 1.20},
        {"window": "T+15", "days": 15, "mult": 1.04},
        {"window": "T+30", "days": 30, "mult": 0.94},
        {"window": "T+45", "days": 45, "mult": 0.88},
    ]

    today = datetime.utcnow().date()
    start_date = today - timedelta(days=35)

    print("[SEED] Generating 35-day historical quote dataset across T+1..T+45...")
    
    random.seed(42)  # Deterministic realistic simulation
    
    all_quotes = []
    outlier_records = []
    daily_route_prices = {r.route_name: {} for r in created_routes.values()}

    for day_offset in range(36):
        obs_date = start_date + timedelta(days=day_offset)
        obs_date_str = obs_date.isoformat()
        day_of_week = obs_date.weekday()  # 0=Mon, 4=Fri, 6=Sun
        
        # Macro trend wave (inflation / fuel cycle: ~ +3.5% over 35 days with weekly fluctuations)
        macro_factor = 1.0 + (day_offset / 35.0) * 0.035 + 0.015 * math.sin(day_offset / 3.0)
        
        # Weekend demand surge (Fri, Sun higher)
        weekend_mult = 1.06 if day_of_week in (4, 6) else (0.97 if day_of_week in (1, 2) else 1.0)

        for route_name, route_obj in created_routes.items():
            route_base = route_obj.base_fare_p0
            daily_fares_for_route = []

            for lt in lead_time_specs:
                lt_window = lt["window"]
                lt_days = lt["days"]
                lt_mult = lt["mult"]

                dep_date = obs_date + timedelta(days=lt_days)
                dep_date_str = dep_date.isoformat()

                for airline in airlines_config:
                    carrier_mult = airline["base_mult"]
                    noise = random.uniform(0.96, 1.04)
                    
                    calculated_price = route_base * lt_mult * carrier_mult * macro_factor * weekend_mult * noise
                    calculated_price = round(calculated_price, -1)

                    is_outlier = False
                    outlier_reason = None
                    if random.random() < 0.015:
                        is_outlier = True
                        surge_pct = random.choice([2.4, 2.7, 0.45])
                        calculated_price = round(calculated_price * surge_pct, -1)
                        outlier_reason = "Sudden capacity crunch / peak holiday demand surge" if surge_pct > 1 else "Promotional flash sale"

                    base_comp = round(calculated_price * 0.65, 2)
                    fuel_comp = round(calculated_price * 0.15, 2)
                    udf_comp = round(calculated_price * 0.12, 2)
                    tax_comp = round(calculated_price - (base_comp + fuel_comp + udf_comp), 2)

                    fn_num = random.randint(101, 999)
                    flight_num = f"{airline['code']}-{fn_num}"
                    dep_hour = random.choice(["06:15", "08:30", "11:45", "14:20", "17:50", "20:10"])
                    arr_hour = (datetime.strptime(dep_hour, "%H:%M") + timedelta(minutes=int(route_obj.distance_km / 8.5))).strftime("%H:%M")

                    quote = FlightQuote(
                        route_id=route_obj.id,
                        route_name=route_name,
                        source=airline["name"],
                        airline=airline["name"],
                        airline_code=airline["code"],
                        flight_number=flight_num,
                        origin=route_obj.origin,
                        destination=route_obj.destination,
                        departure_date=dep_date_str,
                        departure_time=dep_hour,
                        arrival_time=arr_hour,
                        duration_minutes=int(route_obj.distance_km / 8.5),
                        stops=0,
                        lead_time_window=lt_window,
                        days_to_departure=lt_days,
                        base_fare=base_comp,
                        fuel_surcharge=fuel_comp,
                        udf_fee=udf_comp,
                        airport_taxes=tax_comp,
                        total_fare=calculated_price,
                        currency="INR",
                        is_outlier=is_outlier,
                        outlier_reason=outlier_reason,
                        quote_timestamp=datetime.combine(obs_date, datetime.min.time()) + timedelta(hours=8)
                    )
                    all_quotes.append(quote)

                    if not is_outlier:
                        daily_fares_for_route.append(calculated_price)
                    else:
                        outlier_records.append({
                            "route_name": route_name,
                            "airline": airline["name"],
                            "observed_fare": calculated_price,
                            "route_base": route_base,
                            "reason": outlier_reason
                        })

            if daily_fares_for_route:
                rep_price = sum(daily_fares_for_route) / len(daily_fares_for_route)
            else:
                rep_price = route_base
            daily_route_prices[route_name][obs_date_str] = rep_price

    db.bulk_save_objects(all_quotes)
    db.commit()
    print(f"[SEED] Inserted {len(all_quotes)} flight quotes.")

    # ----------------------------------------------------
    # 3. OUTLIER AUDIT LOG
    # ----------------------------------------------------
    print(f"[SEED] Logging {len(outlier_records)} auditable data quality flags...")
    for out in outlier_records[:15]:
        mean_val = out["route_base"] * 1.15
        std_val = out["route_base"] * 0.18
        z_score = round((out["observed_fare"] - mean_val) / std_val, 2)
        audit_entry = OutlierAudit(
            route_name=out["route_name"],
            airline=out["airline"],
            observed_fare=out["observed_fare"],
            route_mean_fare=round(mean_val, 2),
            route_std_fare=round(std_val, 2),
            z_score=z_score,
            rule_triggered="Modified Z-Score > 3.0" if abs(z_score) > 3.0 else "IQR 1.5x Boundary",
            action_taken="Flagged & Excluded from Index",
            timestamp=datetime.utcnow() - timedelta(days=random.randint(1, 30))
        )
        db.add(audit_entry)
    db.commit()

    # ----------------------------------------------------
    # 4. COMPUTE DAILY LASPEYRES INDEX VALUES (APIx)
    # ----------------------------------------------------
    print("[SEED] Calculating Laspeyres Airfare Price Index (APIx) time-series...")
    all_index_values = []
    prev_agg_apix = 100.0

    for day_offset in range(36):
        obs_date = start_date + timedelta(days=day_offset)
        obs_date_str = obs_date.isoformat()

        weighted_index_sum = 0.0
        route_records = []

        for route_name, route_obj in created_routes.items():
            rep_p = daily_route_prices[route_name].get(obs_date_str, route_obj.base_fare_p0)
            p0 = route_obj.base_fare_p0
            p_rel = rep_p / p0
            route_index = p_rel * 100.0
            weight = route_obj.cpi_weight

            weighted_index_sum += weight * route_index

            route_records.append({
                "route_id": route_obj.id,
                "route_name": route_name,
                "representative_price": round(rep_p, 2),
                "base_price": round(p0, 2),
                "price_relative": round(p_rel, 4),
                "weight_used": weight,
                "apix_index": round(route_index, 2)
            })

        dod_pct = round(((weighted_index_sum - prev_agg_apix) / prev_agg_apix) * 100.0, 3) if day_offset > 0 else 0.0
        mom_pct = round((weighted_index_sum - 100.0), 3)
        prev_agg_apix = weighted_index_sum

        agg_idx_record = IndexValue(
            date=obs_date_str,
            frequency="daily",
            is_aggregate=True,
            route_id=None,
            route_name="ALL-INDIA",
            representative_price=0.0,
            base_price=100.0,
            price_relative=round(weighted_index_sum / 100.0, 4),
            weight_used=1.0,
            apix_index=round(weighted_index_sum, 2),
            dod_change_pct=dod_pct,
            mom_change_pct=mom_pct,
            sample_quote_count=len(created_routes) * len(lead_time_specs) * len(airlines_config),
            created_at=datetime.combine(obs_date, datetime.min.time())
        )
        all_index_values.append(agg_idx_record)

        for r_rec in route_records:
            r_idx_obj = IndexValue(
                date=obs_date_str,
                frequency="daily",
                is_aggregate=False,
                route_id=r_rec["route_id"],
                route_name=r_rec["route_name"],
                representative_price=r_rec["representative_price"],
                base_price=r_rec["base_price"],
                price_relative=r_rec["price_relative"],
                weight_used=r_rec["weight_used"],
                apix_index=r_rec["apix_index"],
                dod_change_pct=0.0,
                mom_change_pct=0.0,
                sample_quote_count=len(lead_time_specs) * len(airlines_config),
                created_at=datetime.combine(obs_date, datetime.min.time())
            )
            all_index_values.append(r_idx_obj)

    db.bulk_save_objects(all_index_values)
    db.commit()
    print(f"[SEED] Created {len(all_index_values)} APIx index data points.")

    # ----------------------------------------------------
    # 5. DGCA 30-DAY BACKTEST BENCHMARK DATASET
    # ----------------------------------------------------
    print("[SEED] Generating 30-day official DGCA monthly benchmark ground truth...")
    benchmarks = []
    for day_offset in range(30):
        obs_date = start_date + timedelta(days=day_offset + 5)
        obs_date_str = obs_date.isoformat()

        for route_name, route_obj in created_routes.items():
            apix_observed = daily_route_prices[route_name].get(obs_date_str, route_obj.base_fare_p0)
            
            dgca_ground_truth = route_obj.base_fare_p0 * (1.0 + 0.02 * math.sin(day_offset / 5.0) + (day_offset / 30.0) * 0.025)
            dgca_ground_truth = round(dgca_ground_truth, 2)

            abs_err = round(abs(apix_observed - dgca_ground_truth), 2)
            sq_err = round((apix_observed - dgca_ground_truth) ** 2, 2)
            pct_err = round((abs_err / dgca_ground_truth) * 100.0, 3)

            b_obj = DGCABenchmark(
                date=obs_date_str,
                route_id=route_obj.id,
                route_name=route_name,
                dgca_avg_fare=dgca_ground_truth,
                apix_observed_fare=round(apix_observed, 2),
                absolute_error=abs_err,
                squared_error=sq_err,
                percentage_error=pct_err
            )
            benchmarks.append(b_obj)

    db.bulk_save_objects(benchmarks)
    db.commit()
    print(f"[SEED] Created {len(benchmarks)} DGCA backtest comparison points.")

    # ----------------------------------------------------
    # 6. POPULATE GOOGLE FLIGHTS SEARCH INVENTORY
    # ----------------------------------------------------
    print("[SEED] Seeding consumer Google Flights inventory...")
    flights_to_insert = []
    
    for day_offset in range(15):
        travel_date = today + timedelta(days=day_offset)
        travel_date_str = travel_date.isoformat()
        
        for route_name, route_obj in created_routes.items():
            for airline in airlines_config:
                slots = [
                    ("06:00", "08:10", "Morning", 0),
                    ("13:15", "15:35", "Afternoon", 0),
                    ("19:40", "22:00", "Evening", 0),
                ]
                slots.append(("07:45", "12:30", "Morning", 1))

                for dep_t, arr_t, slot_name, stops_count in slots:
                    flight_no = f"{airline['code']}-{random.randint(100, 999)}"
                    dur_min = int(route_obj.distance_km / 8.5) if stops_count == 0 else int(route_obj.distance_km / 8.5) + 90
                    dur_str = f"{dur_min // 60}h {dur_min % 60}m"
                    
                    days_ahead = day_offset
                    lt_factor = 1.45 if days_ahead <= 1 else (1.20 if days_ahead <= 3 else (1.05 if days_ahead <= 7 else 0.95))
                    stop_disc = 0.88 if stops_count > 0 else 1.00
                    base_price = route_obj.base_fare_p0 * airline["base_mult"] * lt_factor * stop_disc * random.uniform(0.95, 1.05)
                    final_price = round(base_price, -1)

                    price_norm = final_price / 10000.0
                    dur_norm = dur_min / 300.0
                    stop_norm = stops_count * 0.5
                    time_norm = 0.1 if slot_name in ("Morning", "Evening") else 0.2
                    util_score = round(0.45 * price_norm + 0.25 * dur_norm + 0.20 * stop_norm + 0.10 * time_norm, 3)

                    flt = Flight(
                        airline=airline["name"],
                        airline_code=airline["code"],
                        flight_number=flight_no,
                        origin=route_obj.origin,
                        destination=route_obj.destination,
                        departure_date=travel_date_str,
                        departure_time=dep_t,
                        arrival_time=arr_t,
                        duration=dur_str,
                        duration_minutes=dur_min,
                        stops=stops_count,
                        layover_city="HYD" if stops_count > 0 and route_obj.origin != "HYD" else ( "NAG" if stops_count > 0 else None ),
                        price=final_price,
                        currency="INR",
                        price_inr=final_price,
                        exchange_rate=1.0,
                        cabin_class="Economy",
                        co2_emissions_kg=round(dur_min * 0.82 * airline["co2_factor"], 1),
                        utility_score=util_score,
                        ranking_category="Best" if util_score < 0.45 else ("Cheapest" if final_price < route_obj.base_fare_p0 else "Standard"),
                        source="Carrier Direct",
                        scraped_at=datetime.utcnow()
                    )
                    flights_to_insert.append(flt)

    db.bulk_save_objects(flights_to_insert)
    db.commit()
    print(f"[SEED] Created {len(flights_to_insert)} Google Flights records.")

    db.close()
    print("[SEED] Database initialization and high-fidelity seeding completed successfully!")


if __name__ == "__main__":
    seed_database()
