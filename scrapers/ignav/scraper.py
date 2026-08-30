import os
from typing import Any

import requests
from dotenv import load_dotenv

from scrapers.base_scraper import BaseScraper
from services.currency_service import CurrencyService


load_dotenv()


class IgnavScraper(BaseScraper):

    BASE_URL = "https://ignav.com"
    SEARCH_ENDPOINT = "/api/fares/one-way"

    def __init__(self):

        super().__init__("Ignav")

        self.api_key = os.getenv("IGNAV_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "IGNAV_API_KEY is missing from .env"
            )

        self.session = requests.Session()

        self.session.headers.update({
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        })

        self.currency_service = CurrencyService()

    def search(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:

        if return_date:
            raise NotImplementedError(
                "Round-trip search will be added later."
            )

        payload = {
            "origin": origin.upper().strip(),
            "destination": destination.upper().strip(),
            "departure_date": departure_date
        }

        print(
            f"[Ignav] Searching "
            f"{origin.upper()} -> "
            f"{destination.upper()} "
            f"on {departure_date}"
        )

        response = self.fetch(
            self.BASE_URL + self.SEARCH_ENDPOINT,
            payload
        )

        flights = self.parse(response)

        return self.normalize_all(flights)

    def fetch(
        self,
        url: str,
        payload: dict
    ) -> requests.Response:

        try:

            response = self.session.post(
                url,
                json=payload,
                timeout=30
            )

            print(
                f"[Ignav] HTTP Status: "
                f"{response.status_code}"
            )

            response.raise_for_status()

            return response

        except requests.exceptions.Timeout:

            raise RuntimeError(
                "Ignav request timed out."
            )

        except requests.exceptions.RequestException as e:

            raise RuntimeError(
                f"Ignav request failed: {e}"
            )

    def parse(
        self,
        response: requests.Response
    ) -> list[dict[str, Any]]:

        try:

            data = response.json()

        except ValueError:

            raise RuntimeError(
                "Ignav returned invalid JSON."
            )

        itineraries = data.get(
            "itineraries",
            []
        )

        if not itineraries:

            print(
                "[Ignav] No itineraries returned."
            )

            return []

        # Get currency from first itinerary.
        # One exchange-rate request per search.
        first_price = itineraries[0].get(
            "price",
            {}
        )

        search_currency = first_price.get(
            "currency",
            "USD"
        )

        try:

            exchange_rate = (
                self.currency_service.get_exchange_rate(
                    from_currency=search_currency,
                    to_currency="INR"
                )
            )

            print(
                f"[Ignav] Exchange rate: "
                f"1 {search_currency} = "
                f"{exchange_rate} INR"
            )

        except Exception as e:

            print(
                f"[Ignav] Currency conversion failed: {e}"
            )

            exchange_rate = None

        flights = []

        for itinerary in itineraries:

            price_data = itinerary.get(
                "price",
                {}
            )

            outbound = itinerary.get(
                "outbound",
                {}
            )

            segments = outbound.get(
                "segments",
                []
            )

            if not segments:
                continue

            first_segment = segments[0]

            last_segment = segments[-1]

            stops = max(
                len(segments) - 1,
                0
            )

            flight_numbers = []

            for segment in segments:

                flight_number = segment.get(
                    "flight_number"
                )

                if flight_number:

                    flight_numbers.append(
                        str(flight_number)
                    )

            flight_number = ", ".join(
                flight_numbers
            )

            aircraft = []

            for segment in segments:

                aircraft_name = segment.get(
                    "aircraft"
                )

                if aircraft_name:

                    aircraft.append(
                        aircraft_name
                    )

            aircraft_string = ", ".join(
                aircraft
            )

            original_price = price_data.get(
                "amount"
            )

            original_currency = price_data.get(
                "currency",
                search_currency
            )

            price_inr = None
            flight_exchange_rate = exchange_rate

            if original_price is not None:

                if original_currency == search_currency:

                    if exchange_rate is not None:

                        price_inr = (
                            self.currency_service.convert(
                                amount=float(original_price),
                                exchange_rate=exchange_rate
                            )
                        )

                else:

                    try:

                        flight_exchange_rate = (
                            self.currency_service.get_exchange_rate(
                                from_currency=original_currency,
                                to_currency="INR"
                            )
                        )

                        price_inr = (
                            self.currency_service.convert(
                                amount=float(original_price),
                                exchange_rate=flight_exchange_rate
                            )
                        )

                    except Exception as e:

                        print(
                            f"[Ignav] Could not convert "
                            f"{original_currency} to INR: {e}"
                        )

                        price_inr = None
                        flight_exchange_rate = None

            flight = {

                "airline": outbound.get(
                    "carrier"
                ),

                "flight_number": flight_number,

                "origin": first_segment.get(
                    "departure_airport"
                ),

                "destination": last_segment.get(
                    "arrival_airport"
                ),

                "departure_date": data.get(
                    "departure_date"
                ),

                "departure_time": first_segment.get(
                    "departure_time_local"
                ),

                "arrival_time": last_segment.get(
                    "arrival_time_local"
                ),

                "duration": outbound.get(
                    "duration_minutes"
                ),

                "stops": stops,

                "price": original_price,

                "currency": original_currency,

                "price_inr": price_inr,

                "exchange_rate": flight_exchange_rate,

                "source": self.source_name,

                "return_date": None,

                "cabin_class": itinerary.get(
                    "cabin_class"
                ),

                "aircraft": aircraft_string,

                "ignav_id": itinerary.get(
                    "ignav_id"
                ),

                "self_transfer": itinerary.get(
                    "requires_self_transfer",
                    False
                )
            }

            flights.append(
                flight
            )

        print(
            f"[Ignav] Parsed "
            f"{len(flights)} flights"
        )

        return flights