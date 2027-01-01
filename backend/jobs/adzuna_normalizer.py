from datetime import datetime
import re
from turtle import title

from django.utils import timezone
from django.utils.html import strip_tags
from html import unescape

from jobs.skill_extractor import extract_job_skills


def normalize_adzuna_job(raw_job):

    # =================================================
    # BASIC INFORMATION
    # =================================================

    title = (raw_job.get("title") or "").strip()

    company = raw_job.get("company") or {}
    company_name = (company.get("display_name") or "").strip()

    if not title:
        return None

    if not company_name:
        company_name = "Company not disclosed"

    # =================================================
    # DESCRIPTION
    # =================================================

    raw_description = raw_job.get("description") or ""

    description = unescape(
        strip_tags(raw_description)
    ).strip()

    description_lower = description.lower()

    # =================================================
    # JOB TYPE
    # =================================================

    contract_time = (
        raw_job.get("contract_time") or ""
    ).lower()

    contract_type = (
        raw_job.get("contract_type") or ""
    ).lower()

    combined_type = contract_time + " " + contract_type

    if "intern" in title.lower():
        job_type = "INTERNSHIP"

    elif "part_time" in combined_type or "part-time" in combined_type:
        job_type = "PART_TIME"

    elif "contract" in combined_type or "freelance" in combined_type:
        job_type = "CONTRACT"

    else:
        job_type = "FULL_TIME"

       # =================================================
    # EXPERIENCE LEVEL
    # =================================================

    title_lower = title.lower()

    senior_keywords = [
        "senior", "lead", "principal",
        "staff", "director", "manager",
        "head of", "executive"
    ]

    entry_keywords = [
        "junior", "graduate", "entry level",
        "entry-level", "fresher", "freshers",
        "trainee"
    ]

    fresher_phrases = [
        "freshers welcome",
        "fresher welcome",
        "no experience required",
        "zero experience",
        "recent graduate",
        "new graduates",
        "0 years experience",
        "fresh graduates",
"fresh graduate",

    ]

    if any(word in title_lower for word in senior_keywords):

        experience_level = "EXPERIENCED"

    elif "intern" in title_lower:

        experience_level = "INTERN"

    elif any(word in title_lower for word in entry_keywords):

        experience_level = "ENTRY_LEVEL"

    elif any(phrase in description_lower for phrase in fresher_phrases):

        experience_level = "ENTRY_LEVEL"

    else:

        # Detect experience ranges such as:
        # 2-5 years
        # 2 to 5 years
        # 0-1 years
        # 3+ years

        range_patterns = [
            r"\b(\d+)\s*(?:-|to)\s*(\d+)\s*years?\b",
        ]

        minimum_years = []

        for pattern in range_patterns:

            matches = re.findall(pattern, description_lower)

            for match in matches:
                minimum_years.append(int(match[0]))

        # Detect expressions such as:
        # 3+ years
        # minimum 2 years
        # at least 2 years

        single_patterns = [
    r"\b(\d+)\s*\+\s*years?\b",
    r"\bminimum\s+(?:of\s+)?(\d+)\s+years?\b",
    r"\bat\s+least\s+(\d+)\s+years?\b",
    r"\b(\d+)\s+years?\s+of\s+experience\b",
    r"\b(\d+)\s+years?\s+experience\b",
    r"\b(?:total\s+)?experience\s*:\s*(\d+)\s*(?:years?|yrs?)\b",
    r"\btotal\s+exp(?:erience)?\s*:\s*(\d+)\s*(?:years?|yrs?)\b",
    r"\b(\d+)\s*(?:years?|yrs?)\s+experience\b",
]

        for pattern in single_patterns:

            matches = re.findall(pattern, description_lower)

            minimum_years.extend(
                int(match) for match in matches
            )

        if minimum_years:

            if max(minimum_years) >= 2:
                experience_level = "EXPERIENCED"

            else:
                experience_level = "ENTRY_LEVEL"

        else:

            experience_level = "UNKNOWN"

    # =================================================
    # TECHNICAL SKILLS
    # =================================================

    skill_data = extract_job_skills(
        tags=[],
        description=raw_description
    )

    required_skills = skill_data["required_skills"]
    preferred_skills = skill_data["preferred_skills"]
    contextual_skills = skill_data["contextual_skills"]

    # =================================================
    # PUBLICATION DATE
    # =================================================

    posted_at = None

    created = raw_job.get("created")

    if created:

        try:
            posted_at = datetime.fromisoformat(
                created.replace("Z", "+00:00")
            )

            if timezone.is_naive(posted_at):
                posted_at = timezone.make_aware(posted_at)

        except (ValueError, TypeError):
            posted_at = None

    # =================================================
    # LOCATION
    # =================================================

    location_data = raw_job.get("location") or {}

    location = (
        location_data.get("display_name") or "India"
    ).strip()

    # =================================================
    # APPLICATION URL
    # =================================================

    application_url = (
        raw_job.get("redirect_url") or ""
    ).strip()

    if not application_url.startswith(("http://", "https://")):
        return None

    # =================================================
    # SALARY
    # =================================================

    def parse_salary(value):

        try:
            return float(value) if value is not None else None

        except (ValueError, TypeError):
            return None

    salary_min = parse_salary(raw_job.get("salary_min"))
    salary_max = parse_salary(raw_job.get("salary_max"))

    salary_prediction = raw_job.get("salary_is_predicted")

    if salary_prediction is None:
        salary_is_predicted = None

    elif isinstance(salary_prediction, bool):
        salary_is_predicted = salary_prediction

    elif str(salary_prediction).strip().lower() in ("1", "true", "yes"):
        salary_is_predicted = True

    elif str(salary_prediction).strip().lower() in ("0", "false", "no"):
        salary_is_predicted = False

    else:
        salary_is_predicted = None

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

        "salary_min": salary_min,

"salary_max": salary_max,

"salary_currency": "INR",

"salary_period": "UNKNOWN",

"salary_is_predicted": salary_is_predicted,

        "application_url": application_url,

        "source": "ADZUNA",

        "source_job_id": str(raw_job.get("id", "")),

        "raw_source_data": raw_job,

        "posted_at": posted_at,

    }