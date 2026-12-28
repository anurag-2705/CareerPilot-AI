from datetime import datetime
import re

from django.utils import timezone
from django.utils.html import strip_tags
from html import unescape

from jobs.skill_extractor import extract_job_skills


def normalize_remotive_job(raw_job):

    # =================================================
    # JOB TYPE
    # =================================================

    job_type_mapping = {
        "full_time": "FULL_TIME",
        "part_time": "PART_TIME",
        "contract": "CONTRACT",
        "freelance": "CONTRACT",
    }

    job_type = job_type_mapping.get(
        raw_job.get("job_type", "").lower()
    )

    if not job_type:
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
    # EXPERIENCE LEVEL CLASSIFICATION
    # =================================================

    title = raw_job.get(
        "title", ""
    ).strip().lower()

    senior_keywords = [
        "senior",
        "lead",
        "principal",
        "staff",
        "manager",
        "director",
        "head of",
        "tier iii",
        "tier 3",
    ]

    if "intern" in title:

        experience_level = "INTERN"

    elif any(
        word in title for word in senior_keywords
    ):

        experience_level = "EXPERIENCED"

    elif any(
        word in title
        for word in ["junior", "entry level", "graduate"]
    ):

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
    # TECHNICAL SKILL EXTRACTION
    # =================================================

    skill_data = extract_job_skills(
    tags=raw_job.get("tags", []),
    description=raw_description
    )

    required_skills = skill_data["required_skills"]
    preferred_skills = skill_data["preferred_skills"]
    contextual_skills = skill_data["contextual_skills"]

    # =================================================
    # PUBLICATION DATE
    # =================================================

    publication_date = raw_job.get(
        "publication_date"
    )

    posted_at = None

    if publication_date:

        try:

            posted_at = datetime.fromisoformat(
                publication_date.replace("Z", "+00:00")
            )

            if timezone.is_naive(posted_at):

                posted_at = timezone.make_aware(
                    posted_at
                )

        except (ValueError, TypeError):

            posted_at = None

    # =================================================
    # FINAL NORMALIZED JOB
    # =================================================

    return {

        "title": raw_job.get(
            "title", ""
        ).strip(),

        "company_name": raw_job.get(
            "company_name", ""
        ).strip(),

        "description": description,

        "location": raw_job.get(
            "candidate_required_location", ""
        ),

        "job_type": job_type,

        "experience_level": experience_level,

        "required_skills": required_skills,

        "preferred_skills": preferred_skills,

"contextual_skills": contextual_skills,

        "application_url": raw_job.get(
            "url", ""
        ),

        "source": "REMOTIVE",

        "source_job_id": str(
            raw_job.get("id", "")
        ),

        "posted_at": posted_at,
    }