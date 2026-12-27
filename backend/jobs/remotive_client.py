import requests


class RemotiveClient:

    BASE_URL = "https://remotive.com/api/remote-jobs"

    def fetch_jobs(self, search="python", limit=20):

        params = {
            "search": search,
            "limit": limit
        }

        try:
            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()

            jobs = data.get("jobs", [])

            print(f"Successfully fetched {len(jobs)} jobs.")

            return jobs

        except requests.exceptions.RequestException as error:

            print(f"Remotive API error: {error}")

            return []