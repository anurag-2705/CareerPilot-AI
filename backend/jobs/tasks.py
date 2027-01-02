import time

from celery import shared_task
from django.core.management import call_command
from django.utils import timezone

from jobs.models import IngestionLog

from jobs.adzuna_ingestion import ingest_adzuna_jobs
from jobs.arbeitnow_ingestion import ingest_arbeitnow_jobs
from jobs.remotive_ingestion import ingest_remotive_jobs


@shared_task(name="jobs.deactivate_expired_jobs")
def deactivate_expired_jobs():
    call_command("deactivate_expired_jobs")


@shared_task(name="jobs.ingest_all_sources")
def ingest_all_sources():

    results = {}

    ingestion_sources = {
        "ADZUNA": ingest_adzuna_jobs,
        "ARBEITNOW": ingest_arbeitnow_jobs,
        "REMOTIVE": ingest_remotive_jobs,
    }

    for source_name, ingestion_function in ingestion_sources.items():

        start_time = time.perf_counter()
        log = IngestionLog.objects.create(
            source_name=source_name,
            status="RUNNING",
        )

        try:
            result = ingestion_function()

            log.fetched = result.get("fetched", 0)
            log.created = result.get("created", 0)
            log.duplicates = result.get("duplicates", 0)
            log.sources_created = result.get("sources_created", 0)
            log.failed = result.get("failed", 0)
            log.skipped = result.get("skipped", 0)

            if log.failed > 0 or log.skipped > 0:
                log.status = "PARTIAL"
            else:
                log.status = "SUCCESS"

            results[source_name.lower()] = result

        except Exception as error:

            log.status = "FAILED"
            log.error_message = str(error)

            results[source_name.lower()] = {
                "status": "FAILED",
                "error": str(error),
            }

        finally:
            log.completed_at = timezone.now()
            log.duration_seconds = round(
    time.perf_counter() - start_time, 2
)
            log.save()

    return results