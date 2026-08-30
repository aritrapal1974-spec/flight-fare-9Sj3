from typing import Any


class FlightNormalizer:

    @staticmethod
    def normalize(
        flight: dict[str, Any]
    ) -> dict[str, Any]:

        return {
            "airline": FlightNormalizer.clean_text(
                flight.get("airline")
            ),

            "flight_number": FlightNormalizer.clean_text(
                flight.get("flight_number")
            ),

            "origin": FlightNormalizer.clean_airport(
                flight.get("origin")
            ),

            "destination": FlightNormalizer.clean_airport(
                flight.get("destination")
            ),

            "departure_time": FlightNormalizer.clean_text(
                flight.get("departure_time")
            ),

            "arrival_time": FlightNormalizer.clean_text(
                flight.get("arrival_time")
            ),

            "duration": FlightNormalizer.clean_text(
                flight.get("duration")
            ),

            "stops": FlightNormalizer.clean_stops(
                flight.get("stops")
            ),

            "price": FlightNormalizer.clean_price(
                flight.get("price")
            ),

            "currency": (
                flight.get("currency") or "INR"
            ).upper(),

            "source": FlightNormalizer.clean_text(
                flight.get("source")
            ),

            "departure_date": flight.get(
                "departure_date"
            ),

            "return_date": flight.get(
                "return_date"
            )
        }

    @staticmethod
    def clean_text(value):

        if value is None:
            return None

        return str(value).strip()

    @staticmethod
    def clean_airport(value):

        if value is None:
            return None

        return str(value).strip().upper()

    @staticmethod
    def clean_price(value):

        if value is None:
            return None

        if isinstance(value, (int, float)):
            return float(value)

        value = (
            str(value)
            .replace("₹", "")
            .replace(",", "")
            .replace("INR", "")
            .strip()
        )

        try:
            return float(value)

        except ValueError:
            return None

    @staticmethod
    def clean_stops(value):

        if value is None:
            return 0

        if isinstance(value, int):
            return value

        text = str(value).lower().strip()

        if "non-stop" in text:
            return 0

        if "nonstop" in text:
            return 0

        if "direct" in text:
            return 0

        try:
            return int(text)

        except ValueError:
            return 0