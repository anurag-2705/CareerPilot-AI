from django.core.management.base import BaseCommand

from jobs.models import Job
from jobs.skill_extractor import extract_technical_skills


class Command(BaseCommand):

    help = "Re-extract and normalize technical skills for existing jobs."

    def handle(self, *args, **options):

        jobs = Job.objects.filter(is_active=True)

        total_jobs = jobs.count()
        updated_jobs = 0

        self.stdout.write(
            self.style.WARNING(
                f"Processing {total_jobs} active jobs..."
            )
        )

        for job in jobs.iterator():

            old_skills = job.required_skills or []

            new_skills = extract_technical_skills(
                tags=old_skills,
                description=job.description or ""
            )

            if old_skills != new_skills:

                job.required_skills = new_skills

                job.save(
                    update_fields=["required_skills"]
                )

                updated_jobs += 1

                self.stdout.write(
                    f"Updated: {job.title}"
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Completed! Processed: {total_jobs}, "
                f"Updated: {updated_jobs}"
            )
        )