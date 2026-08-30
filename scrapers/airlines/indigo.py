from typing import Any

import requests

from scrapers.base_scraper import BaseScraper


class IndigoScraper(BaseScraper):

    def __init__(self):
        super().__init__("IndiGo")

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/142.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
        })

    # ==================================================
    # SEARCH
    # ==================================================

    def search(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> list[dict[str, Any]]:

        print(
            f"[IndiGo] Search: "
            f"{origin} → {destination} "
            f"on {departure_date}"
        )

        # --------------------------------------------------
        # API integration will be added here.
        #
        # We deliberately do not invent an endpoint.
        # --------------------------------------------------

        return []

    # ==================================================
    # FETCH
    # ==================================================

    def fetch(
        self,
        url: str
    ) -> requests.Response:

        try:

            response = self.session.get(
                url,
                timeout=30
            )

            response.raise_for_status()

            return response

        except requests.exceptions.Timeout:

            raise RuntimeError(
                "IndiGo request timed out."
            )

        except requests.exceptions.RequestException as e:

            raise RuntimeError(
                f"IndiGo request failed: {e}"
            )

    # ==================================================
    # PARSE
    # ==================================================

    def parse(
        self,
        response: requests.Response
    ) -> list[dict[str, Any]]:

        try:

            data = response.json()

        except ValueError:

            raise RuntimeError(
                "IndiGo returned a non-JSON response."
            )

        # --------------------------------------------------
        # API-specific parsing will be implemented once
        # the actual permitted response format is known.
        # --------------------------------------------------

        return []