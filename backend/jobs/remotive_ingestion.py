from .remotive_client import RemotiveClient
from .remotive_normalizer import normalize_remotive_job
from .services import ingest_job


def ingest_remotive_jobs(search_terms=None, limit_per_search=20):

    if search_terms is None:
        search_terms = [
            "machine learning",
            "data analyst",
            "python",
            "java",
            "software developer",
            "react",
        ]

    client = RemotiveClient()

    results = {
        "fetched": 0,
        "created": 0,
        "duplicates": 0,
        "sources_created": 0,
        "failed": 0,
    }

    for search in search_terms:

        print(f"\nSearching Remotive for: {search}")

        raw_jobs = client.fetch_jobs(
            search=search,
            limit=limit_per_search
        )

        results["fetched"] += len(raw_jobs)

        for raw_job in raw_jobs:

            try:
                normalized_job = normalize_remotive_job(raw_job)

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
                print(f"Job ingestion failed: {error}")
                results["failed"] += 1

    print("\nRemotive ingestion completed.")
    print(results)

    return results