from jobs.arbeitnow_client import ArbeitnowClient
from jobs.arbeitnow_normalizer import normalize_arbeitnow_job
from jobs.services import ingest_job


def ingest_arbeitnow_jobs(limit=300):

    client = ArbeitnowClient()

    raw_jobs = client.fetch_jobs(limit=limit)

    results = {
        "fetched": len(raw_jobs),
        "created": 0,
        "duplicates": 0,
        "sources_created": 0,
        "failed": 0,
        "skipped": 0,
    }

    for raw_job in raw_jobs:

        try:

            normalized_job = normalize_arbeitnow_job(raw_job)

            if not normalized_job:

                results["skipped"] += 1
                continue

            result = ingest_job(normalized_job)

            if result["job_created"]:
                results["created"] += 1
            else:
                results["duplicates"] += 1

            if result["source_created"]:
                results["sources_created"] += 1

        except Exception as error:

            print(
                f"Arbeitnow ingestion failed: {error}"
            )

            results["failed"] += 1

    return results