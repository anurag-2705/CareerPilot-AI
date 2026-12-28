from datetime import datetime, timezone as datetime_timezone
import re

from django.utils.html import strip_tags
from html import unescape

from jobs.skill_extractor import extract_job_skills


def normalize_arbeitnow_job(raw_job):

    # =================================================
    # BASIC INFORMATION
    # =================================================

    title = raw_job.get("title", "").strip()
    company_name = raw_job.get("company_name", "").strip()

    if not title or not company_name:
        return None

    # =================================================
    # DESCRIPTION
    # =================================================

    raw_description = raw_job.get("description", "") or ""

    description = unescape(
        strip_tags(raw_description)
    ).strip()

    description_lower = description.lower()

    # =================================================
    # JOB TYPES
    # =================================================

    raw_job_types = raw_job.get("job_types", [])

    if isinstance(raw_job_types, str):
        raw_job_types = [raw_job_types]

    job_types_text = " ".join(
        raw_job_types
    ).lower()

    if any(word in job_types_text for word in [
        "intern",
        "internship",
        "praktikum",
        "student"
    ]):
        job_type = "INTERNSHIP"

    elif any(word in job_types_text for word in [
        "part time",
        "part-time",
        "teilzeit"
    ]):
        job_type = "PART_TIME"

    elif any(word in job_types_text for word in [
        "contract",
        "freelance",
        "befristet"
    ]):
        job_type = "CONTRACT"

    else:
        job_type = "FULL_TIME"

    # =================================================
    # EXPERIENCE LEVEL
    # =================================================

    combined_text = (
        title + " " + job_types_text + " " + description_lower
    )

    if any(word in title.lower() for word in [
        "senior",
        "lead",
        "principal",
        "staff",
        "director",
        "head of",
        "executive"
    ]):

        experience_level = "EXPERIENCED"

    elif any(word in job_types_text for word in [
        "intern",
        "internship",
        "student",
        "praktikum"
    ]):

        experience_level = "INTERN"

    elif any(word in job_types_text for word in [
        "entry",
        "berufseinstieg",
        "junior",
        "graduate"
    ]):

        experience_level = "ENTRY_LEVEL"

    elif any(word in title.lower() for word in [
        "junior",
        "graduate",
        "entry level"
    ]):

        experience_level = "ENTRY_LEVEL"

    else:

        years_patterns = [
            r"\b(\d+)\s*\+\s*years?\b",
            r"\b(\d+)\s*-\s*\d+\s*years?\b",
            r"\bminimum\s+of\s+(\d+)\s+years?\b",
            r"\bat\s+least\s+(\d+)\s+years?\b",
            r"\b(\d+)\s+years?\s+of\s+experience\b",
        ]

        detected_years = []

        for pattern in years_patterns:

            matches = re.findall(
                pattern,
                description_lower
            )

            detected_years.extend(
                int(match) for match in matches
            )

        if detected_years and max(detected_years) >= 2:
            experience_level = "EXPERIENCED"

        elif detected_years:
            experience_level = "ENTRY_LEVEL"

        else:
            experience_level = "UNKNOWN"

    # =================================================
    # TECHNICAL SKILLS
    # =================================================

    tags = raw_job.get("tags", [])

    if isinstance(tags, str):
        tags = [tags]

    skill_data = extract_job_skills(
    tags=tags,
    description=raw_description
)

    required_skills = skill_data["required_skills"]
    preferred_skills = skill_data["preferred_skills"]
    contextual_skills = skill_data["contextual_skills"]

    # =================================================
    # PUBLICATION DATE
    # =================================================

    posted_at = None

    created_at = raw_job.get("created_at")

    if created_at:

        try:

            posted_at = datetime.fromtimestamp(
                int(created_at),
                tz=datetime_timezone.utc
            )

        except (ValueError, TypeError, OverflowError):

            posted_at = None

    # =================================================
    # LOCATION
    # =================================================

    location = raw_job.get("location", "").strip()

    if raw_job.get("remote") and "remote" not in location.lower():

        location = (
            f"{location} | Remote"
            if location
            else "Remote"
        )

    # =================================================
    # APPLICATION URL
    # =================================================

    application_url = raw_job.get("url", "").strip()

    if not application_url.startswith(("http://", "https://")):
        return None

    # =================================================
    # FINAL NORMALIZED JOB
    # =================================================

    return {

        "title": title,

        "company_name": company_name,

        "description": description,

        "location": location,

        "job_type": job_type,

        "experience_level": experience_level,

        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "contextual_skills": contextual_skills,

        "application_url": application_url,

        "source": "ARBEITNOW",

        "source_job_id": str(
            raw_job.get("slug", "")
        ),

        "posted_at": posted_at,

    }