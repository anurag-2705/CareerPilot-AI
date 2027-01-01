
from .adzuna_client import AdzunaClient
from .adzuna_normalizer import normalize_adzuna_job
from .services import ingest_job


def ingest_adzuna_jobs(
    search_terms=None,
    limit_per_search=20,
    location="India"
):

    if search_terms is None:
        search_terms = [
            "machine learning",
            "artificial intelligence",
            "data analyst",
            "python developer",
            "java developer",
            "software developer",
            "react developer",
        ]

    client = AdzunaClient()

    results = {
        "fetched": 0,
        "created": 0,
        "duplicates": 0,
        "sources_created": 0,
        "failed": 0,
    }

    for search in search_terms:

        print(f"\nSearching Adzuna for: {search}")

        raw_jobs = client.fetch_jobs(
            search=search,
            location=location,
            limit=limit_per_search
        )

        results["fetched"] += len(raw_jobs)

        for raw_job in raw_jobs:

            try:

                normalized_job = normalize_adzuna_job(raw_job)

                if not normalized_job:
                    results["failed"] += 1
                    continue

                result = ingest_job(normalized_job)

                if result["job_created"]:
                    results["created"] += 1
                else:
                    results["duplicates"] += 1

                if result["source_created"]:
                    results["sources_created"] += 1

            except Exception as error:

                print(f"Adzuna job ingestion failed: {error}")

                results["failed"] += 1

    print("\nAdzuna ingestion completed.")
    print(results)

    return results
