import requests


class ArbeitnowClient:

    BASE_URL = "https://www.arbeitnow.com/api/job-board-api"

    def fetch_jobs(self, limit=300):

        all_jobs = []
        next_url = self.BASE_URL

        try:

            while next_url and len(all_jobs) < limit:

                response = requests.get(
                    next_url,
                    timeout=30
                )

                response.raise_for_status()

                data = response.json()

                jobs = data.get("data", [])

                remaining = limit - len(all_jobs)

                all_jobs.extend(jobs[:remaining])

                next_url = data.get(
                    "links", {}
                ).get("next")

                print(
                    f"Fetched {len(all_jobs)} Arbeitnow jobs..."
                )

            print(
                f"Successfully fetched {len(all_jobs)} Arbeitnow jobs."
            )

            return all_jobs

        except requests.exceptions.RequestException as error:

            print(
                f"Arbeitnow API error: {error}"
            )

            return all_jobs