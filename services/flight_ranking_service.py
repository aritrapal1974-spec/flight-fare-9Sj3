from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from model.models import Flight


class FlightRankingService:

    @staticmethod
    def search_flights(
        db: Session,
        origin: str,
        destination: str,
        departure_date: str | None = None,
        max_stops: int | None = None,
        airline: str | None = None,
        max_price: float | None = None,
        sort_by: str = "best"
    ) -> dict[str, Any]:
        """
        Search and categorize flights using Google Flights multi-factor utility ranking:
        - 'best': Balance of Price, Duration, Stops, and Timing
        - 'cheapest': Strict price ascending
        - 'fastest': Strict duration ascending
        """
        query = db.query(Flight).filter(
            Flight.origin == origin.upper().strip(),
            Flight.destination == destination.upper().strip()
        )

        if departure_date:
            query = query.filter(Flight.departure_date == departure_date)

        if max_stops is not None:
            query = query.filter(Flight.stops <= max_stops)

        if airline:
            query = query.filter(Flight.airline == airline)

        if max_price:
            query = query.filter(Flight.price_inr <= max_price)

        all_results = query.all()

        if not all_results:
            # Fallback to any date for this route if exact date has no records
            query_fallback = db.query(Flight).filter(
                Flight.origin == origin.upper().strip(),
                Flight.destination == destination.upper().strip()
            )
            if max_stops is not None:
                query_fallback = query_fallback.filter(Flight.stops <= max_stops)
            all_results = query_fallback.limit(20).all()

        flights_data = [
            {
                "id": f.id,
                "airline": f.airline,
                "airline_code": f.airline_code or "6E",
                "flight_number": f.flight_number,
                "origin": f.origin,
                "destination": f.destination,
                "departure_date": f.departure_date,
                "departure_time": f.departure_time,
                "arrival_time": f.arrival_time,
                "duration": f.duration,
                "duration_minutes": f.duration_minutes,
                "stops": f.stops,
                "layover_city": f.layover_city,
                "price": f.price,
                "currency": f.currency,
                "price_inr": f.price_inr,
                "cabin_class": f.cabin_class,
                "co2_emissions_kg": f.co2_emissions_kg,
                "utility_score": f.utility_score,
                "source": f.source
            }
            for f in all_results
        ]

        # Categorize into tabs
        best_flights = sorted(flights_data, key=lambda x: x["utility_score"])
        cheapest_flights = sorted(flights_data, key=lambda x: x["price_inr"])
        fastest_flights = sorted(flights_data, key=lambda x: x["duration_minutes"])

        # Determine returned primary list based on sort_by
        if sort_by == "cheapest":
            primary_list = cheapest_flights
        elif sort_by == "fastest":
            primary_list = fastest_flights
        else:
            primary_list = best_flights

        cheapest_price = cheapest_flights[0]["price_inr"] if cheapest_flights else 0.0
        fastest_duration = fastest_flights[0]["duration"] if fastest_flights else "N/A"

        return {
            "origin": origin.upper(),
            "destination": destination.upper(),
            "departure_date": departure_date,
            "total_found": len(flights_data),
            "cheapest_price_inr": cheapest_price,
            "fastest_duration": fastest_duration,
            "flights": primary_list,
            "top_best": best_flights[:3],
            "top_cheapest": cheapest_flights[:3],
            "top_fastest": fastest_flights[:3]
        }
