
import requests
from django.conf import settings


class AdzunaClient:

    BASE_URL = "https://api.adzuna.com/v1/api/jobs/in/search/1"

    def fetch_jobs(self, search="python", location=None, limit=20):

        app_id = settings.ADZUNA_APP_ID
        app_key = settings.ADZUNA_APP_KEY

        if not app_id or not app_key:
            raise ValueError("Adzuna API credentials are missing.")

        params = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": min(limit, 50),
            "what": search,
            "content-type": "application/json",
        }

        if location:
            params["where"] = location

        try:
            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()
            jobs = data.get("results", [])

            print(
                f"Adzuna: fetched {len(jobs)} jobs "
                f"for '{search}'."
            )

            return jobs

        except requests.exceptions.RequestException as error:
            print(f"Adzuna API error: {error}")
            return []
