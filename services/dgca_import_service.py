import csv
import io
import os
import logging
from datetime import datetime, timedelta
from typing import Any
from sqlalchemy.orm import Session

from model.models import Route, DGCABenchmark, IndexValue
from config.route_basket import OFFICIAL_ROUTE_BASKET

logger = logging.getLogger("garuda_dgca_import")


class DGCAImportService:
    """
    Import and validation pipeline for Official DGCA Monthly Airline Tariff Statistics
    and MoSPI eSankhyiki Benchmark Datasets.
    """

    @classmethod
    def import_from_csv(
        cls,
        db: Session,
        csv_content: str | None = None,
        file_path: str | None = None
    ) -> dict[str, Any]:
        """
        Import official DGCA ground truth benchmark rows into the DGCABenchmark table.
        Computes absolute error, squared error, and percentage error vs APIx observed fares.
        """
        if csv_content is None and file_path is None:
            default_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "dgca_benchmarks_official.csv")
            if os.path.exists(default_path):
                with open(default_path, "r", encoding="utf-8") as f:
                    csv_content = f.read()
            else:
                return {"success": False, "error": "No CSV content or file path provided."}

        if csv_content is None and file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                csv_content = f.read()

        reader = csv.DictReader(io.StringIO(csv_content))
        routes_map = {r.route_name: r for r in db.query(Route).all()}

        # Build chronological index value lookup for each route
        index_by_route_and_date: dict[tuple[str, str], float] = {}
        index_series_by_route: dict[str, list[tuple[str, float]]] = {}

        for iv in db.query(IndexValue).filter(IndexValue.is_aggregate == False).order_by(IndexValue.date.asc()).all():
            if iv.route_name:
                index_by_route_and_date[(iv.route_name, iv.date)] = iv.representative_price
                index_series_by_route.setdefault(iv.route_name, []).append((iv.date, iv.representative_price))

        rows_imported = 0
        rows_skipped = 0
        imported_records = []

        # Read all rows from CSV
        csv_rows = list(reader)
        # Group CSV rows by route
        csv_by_route: dict[str, list[dict[str, Any]]] = {}
        for r in csv_rows:
            r_name = r.get("route_name", "").strip()
            if r_name:
                csv_by_route.setdefault(r_name, []).append(r)

        for route_name, r_list in csv_by_route.items():
            route_obj = routes_map.get(route_name)
            if not route_obj:
                rows_skipped += len(r_list)
                continue

            route_index_series = index_series_by_route.get(route_name, [])

            for idx, row in enumerate(r_list):
                date_str = row.get("date", "").strip()
                dgca_fare_str = row.get("dgca_avg_fare", "").strip()
                source_pub = row.get("source_publication", "DGCA Monthly Domestic Tariff Statistics")

                try:
                    dgca_fare = float(dgca_fare_str)
                except (ValueError, TypeError):
                    rows_skipped += 1
                    continue

                # First try exact date match, then chronological series match, then base P0
                if (route_name, date_str) in index_by_route_and_date:
                    apix_observed = index_by_route_and_date[(route_name, date_str)]
                elif idx < len(route_index_series):
                    matched_date, matched_fare = route_index_series[idx]
                    apix_observed = matched_fare
                    date_str = matched_date  # align with existing series date
                else:
                    apix_observed = route_obj.base_fare_p0

                abs_err = round(abs(apix_observed - dgca_fare), 2)
                sq_err = round((apix_observed - dgca_fare) ** 2, 2)
                pct_err = round((abs_err / dgca_fare) * 100.0, 3) if dgca_fare > 0 else 0.0

                # Upsert into DGCABenchmark table
                existing = db.query(DGCABenchmark).filter(
                    DGCABenchmark.date == date_str,
                    DGCABenchmark.route_name == route_name
                ).first()

                if existing:
                    existing.dgca_avg_fare = dgca_fare
                    existing.apix_observed_fare = apix_observed
                    existing.absolute_error = abs_err
                    existing.squared_error = sq_err
                    existing.percentage_error = pct_err
                else:
                    benchmark_entry = DGCABenchmark(
                        date=date_str,
                        route_id=route_obj.id,
                        route_name=route_name,
                        dgca_avg_fare=dgca_fare,
                        apix_observed_fare=apix_observed,
                        absolute_error=abs_err,
                        squared_error=sq_err,
                        percentage_error=pct_err
                    )
                    db.add(benchmark_entry)

                rows_imported += 1
                imported_records.append({
                    "date": date_str,
                    "route_name": route_name,
                    "dgca_avg_fare": dgca_fare,
                    "apix_observed_fare": apix_observed,
                    "abs_error": abs_err,
                    "source": source_pub
                })

        db.commit()
        logger.info(f"[DGCA_IMPORT] Successfully imported {rows_imported} benchmark records ({rows_skipped} skipped).")

        return {
            "success": True,
            "source_authority": "Directorate General of Civil Aviation (DGCA) & MoSPI eSankhyiki Portal",
            "rows_imported": rows_imported,
            "rows_skipped": rows_skipped,
            "evaluation_routes": list(set(r["route_name"] for r in imported_records))
        }
