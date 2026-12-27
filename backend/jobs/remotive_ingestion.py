from .remotive_client import RemotiveClient
from .remotive_normalizer import normalize_remotive_job
from .services import ingest_job


def ingest_remotive_jobs(search="python", limit=20):

    client = RemotiveClient()

    raw_jobs = client.fetch_jobs(
        search=search,
        limit=limit
    )

    results = {
        "fetched": len(raw_jobs),
        "created": 0,
        "duplicates": 0,
        "sources_created": 0,
        "failed": 0,
    }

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

    return results