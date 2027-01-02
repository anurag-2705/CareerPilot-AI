from django.core.management.base import BaseCommand
from django.utils import timezone

from jobs.models import Job


class Command(BaseCommand):
    help = "Automatically deactivate jobs whose application deadlines have passed."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview expired jobs without deactivating them.",
        )

    def handle(self, *args, **options):
        now = timezone.now()

        expired_jobs = Job.objects.filter(
            is_active=True,
            deadline__lt=now,
        )

        count = expired_jobs.count()

        if count == 0:
            self.stdout.write(
                self.style.SUCCESS("No expired active jobs found.")
            )
            return

        if options["dry_run"]:
            self.stdout.write(
                self.style.WARNING(
                    f"DRY RUN: {count} expired jobs would be deactivated."
                )
            )
            return

        expired_jobs.update(
            is_active=False,
            updated_at=now,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully deactivated {count} expired jobs."
            )
        )