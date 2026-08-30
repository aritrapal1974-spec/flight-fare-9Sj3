from typing import Any

import requests

from scrapers.base_scraper import BaseScraper


class YatraScraper(BaseScraper):

    BASE_URL = "https://www.yatra.com"

    def __init__(self):
        super().__init__("Yatra")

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
            return_date=return_date,
            passengers=passengers
        )

        print(f"[Yatra] Searching: {url}")

        response = self.fetch(url)

        flights = self.parse(response)

        return self.normalize_all(flights)

    # ==================================================
    # BUILD SEARCH URL
    # ==================================================

    def build_search_url(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str | None = None,
        passengers: int = 1
    ) -> str:

        origin = origin.upper().strip()
        destination = destination.upper().strip()

        url = (
            f"{self.BASE_URL}/flights/"
            f"{origin}-{destination}-flight-tickets.html"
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
                timeout=60
            )

            response.raise_for_status()

            return response

        except requests.exceptions.Timeout:

            raise RuntimeError(
                "Yatra request timed out. "
                "The website may be blocking automated "
                "HTTP requests or loading flight data dynamically."
            )

        except requests.exceptions.RequestException as e:

            raise RuntimeError(
                f"Yatra request failed: {e}"
            )

    # ==================================================
    # PARSE
    # ==================================================

    def parse(
        self,
        response: requests.Response
    ) -> list[dict[str, Any]]:

        """
        Parse Yatra response.

        At this stage we deliberately do not assume
        Yatra's HTML structure.

        Yatra may return a JavaScript application rather
        than flight results directly in the HTML.
        """

        content_type = response.headers.get(
            "content-type",
            ""
        ).lower()

        print(
            f"[Yatra] Status: {response.status_code}"
        )

        print(
            f"[Yatra] Content-Type: {content_type}"
        )

        print(
            f"[Yatra] Response size: "
            f"{len(response.content)} bytes"
        )

        # We don't invent flight records.
        #
        # Once we identify the actual data source/API
        # used by the page, this method will parse it.

        return []