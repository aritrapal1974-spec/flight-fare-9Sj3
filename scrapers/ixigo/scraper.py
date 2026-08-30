from typing import Any

import requests

from scrapers.base_scraper import BaseScraper


class IxigoScraper(BaseScraper):

    BASE_URL = "https://www.ixigo.com"

    def __init__(self):
        super().__init__("Ixigo")

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/142.0.0.0 Safari/537.36"
            ),
            "Accept": (
                "text/html,application/xhtml+xml,"
                "application/xml;q=0.9,image/avif,"
                "image/webp,*/*;q=0.8"
            ),
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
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

        url = self.build_search_url(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            passengers=passengers
        )

        print(f"[Ixigo] Searching: {url}")

        response = self.fetch(url)

        flights = self.parse(response)

        return self.normalize_all(flights)

    # ==================================================
    # BUILD IXIGO SEARCH URL
    # ==================================================

    def build_search_url(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        passengers: int = 1
    ) -> str:

        origin = origin.upper().strip()
        destination = destination.upper().strip()

        # Expected input:
        # YYYY-MM-DD
        #
        # Ixigo URL:
        # DDMMYYYY

        date_parts = departure_date.split("-")

        if len(date_parts) != 3:
            raise ValueError(
                "departure_date must be in YYYY-MM-DD format"
            )

        year, month, day = date_parts

        ixigo_date = f"{day}{month}{year}"

        url = (
            f"{self.BASE_URL}/search/result/flight"
            f"?from={origin}"
            f"&to={destination}"
            f"&date={ixigo_date}"
            f"&adults={passengers}"
            f"&children=0"
            f"&infants=0"
            f"&class=e"
            f"&source=Search+Form"
        )

        return url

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

            print(
                f"[Ixigo] HTTP Status: "
                f"{response.status_code}"
            )

            print(
                f"[Ixigo] Response size: "
                f"{len(response.content)} bytes"
            )

            print(
                f"[Ixigo] Content-Type: "
                f"{response.headers.get('content-type', '')}"
            )

            return response

        except requests.exceptions.Timeout:

            raise RuntimeError(
                "Ixigo request timed out."
            )

        except requests.exceptions.RequestException as e:

            raise RuntimeError(
                f"Ixigo request failed: {e}"
            )

    # ==================================================
    # PARSE
    # ==================================================

    def parse(
        self,
        response: requests.Response
    ) -> list[dict[str, Any]]:

        html = response.text

        print(
            "\n========== IXIGO RESPONSE INSPECTION =========="
        )

        print(
            f"HTML length: {len(html)}"
        )

        # --------------------------------------------------
        # Search for useful keywords
        # --------------------------------------------------

        keywords = [
            "flight",
            "airline",
            "price",
            "IndiGo",
            "Air India",
            "Vistara",
            "SpiceJet",
            "Akasa",
            "Boeing",
            "Airbus",
            "departure",
            "arrival"
        ]

        for keyword in keywords:

            count = html.lower().count(
                keyword.lower()
            )

            print(
                f"{keyword}: {count}"
            )

        # --------------------------------------------------
        # Save HTML response
        # --------------------------------------------------

        output_file = "ixigo_response.html"

        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(html)

        print(
            f"\n[Ixigo] HTML saved to: {output_file}"
        )

        print(
            "================================================\n"
        )

        # --------------------------------------------------
        # IMPORTANT
        # --------------------------------------------------
        #
        # We are not guessing CSS selectors yet.
        #
        # First we inspect the response to determine
        # whether flight information exists directly in
        # the HTML or whether Ixigo loads it dynamically.
        #

        return []