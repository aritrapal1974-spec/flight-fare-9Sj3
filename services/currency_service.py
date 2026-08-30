import requests


class CurrencyService:

    BASE_URL = "https://api.frankfurter.app/latest"

    def __init__(self):

        self.session = requests.Session()

    def get_exchange_rate(
        self,
        from_currency: str,
        to_currency: str = "INR"
    ) -> float:

        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        if from_currency == to_currency:

            return 1.0

        try:

            response = self.session.get(
                self.BASE_URL,
                params={
                    "from": from_currency,
                    "to": to_currency
                },
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            rate = data.get(
                "rates",
                {}
            ).get(
                to_currency
            )

            if rate is None:

                raise RuntimeError(
                    f"Exchange rate unavailable: "
                    f"{from_currency} -> {to_currency}"
                )

            return float(rate)

        except requests.exceptions.RequestException as e:

            raise RuntimeError(
                f"Currency API request failed: {e}"
            )

    def convert(
        self,
        amount: float,
        exchange_rate: float
    ) -> float:

        return round(
            amount * exchange_rate,
            2
        )