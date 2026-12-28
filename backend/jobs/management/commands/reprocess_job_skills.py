from django.core.management.base import BaseCommand

from jobs.models import Job
from jobs.skill_extractor import extract_job_skills


class Command(BaseCommand):

    help = "Safely re-extract job skills with preview support."

    def add_arguments(self, parser):

        parser.add_argument(
            "--apply",
            action="store_true",
            help="Save extracted skills to the database."
        )

    def handle(self, *args, **options):

        apply_changes = options["apply"]

        jobs = Job.objects.filter(
            is_active=True
        ).order_by("id")

        total_jobs = jobs.count()
        updated_jobs = 0
        preview_count = 0

        if apply_changes:

            self.stdout.write(
                self.style.WARNING(
                    "APPLY MODE: Database updates enabled."
                )
            )

        else:

            self.stdout.write(
                self.style.WARNING(
                    "DRY RUN: No database changes will be made."
                )
            )

        self.stdout.write(
            f"Total active jobs: {total_jobs}"
        )

        for job in jobs.iterator():

            skill_data = extract_job_skills(
                tags=[],
                description=job.description or ""
            )

            new_required = skill_data["required_skills"]
            new_preferred = skill_data["preferred_skills"]
            new_contextual = skill_data["contextual_skills"]

            changed = (
                job.required_skills != new_required
                or job.preferred_skills != new_preferred
                or job.contextual_skills != new_contextual
            )

            if not changed:
                continue

            updated_jobs += 1

            if preview_count < 20:

                self.stdout.write("\n" + "=" * 50)

                self.stdout.write(
                    f"ID: {job.id} | JOB: {job.title}"
                )

                self.stdout.write(
                    f"OLD REQUIRED: {job.required_skills}"
                )

                self.stdout.write(
                    f"NEW REQUIRED: {new_required}"
                )

                self.stdout.write(
                    f"NEW PREFERRED: {new_preferred}"
                )

                self.stdout.write(
                    f"NEW CONTEXTUAL: {new_contextual}"
                )

                preview_count += 1

            if apply_changes:

                job.required_skills = new_required
                job.preferred_skills = new_preferred
                job.contextual_skills = new_contextual

                job.save(
                    update_fields=[
                        "required_skills",
                        "preferred_skills",
                        "contextual_skills",
                    ]
                )

        self.stdout.write("\n" + "=" * 50)

        self.stdout.write(
            f"Total jobs processed: {total_jobs}"
        )

        self.stdout.write(
            f"Jobs requiring updates: {updated_jobs}"
        )

        if not apply_changes:

            self.stdout.write(
                self.style.SUCCESS(
                    "Preview completed. Database was NOT modified."
                )
            )

        else:

            self.stdout.write(
                self.style.SUCCESS(
                    f"Successfully updated {updated_jobs} jobs."
                )
            )