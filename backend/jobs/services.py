import re

from rapidfuzz import fuzz
from urllib.parse import urlparse, urlunparse

from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Job, JobSource
from .relevance_classifier import classify_job


# =====================================================
# TEXT NORMALIZATION
# =====================================================

def normalize_text(value):
    """
    Normalize text for consistent comparison.
    """

    if not value:
        return ""

    value = value.lower().strip()
    value = re.sub(r'\s+', ' ', value)
    value = re.sub(r'[^\w\s]', '', value)

    return value


def normalize_company_name(company):
    """
    Normalize company names.
    """

    company = normalize_text(company)

    suffixes = [
        'private limited',
        'pvt ltd',
        'limited',
        'ltd',
        'inc',
        'llc'
    ]

    for suffix in suffixes:

        if company.endswith(suffix):
            company = company[:-len(suffix)].strip()

    return company


def normalize_job_title(title):
    return normalize_text(title)


def normalize_location(location):
    location = normalize_text(location)

    if not location:
        return ""

    aliases = {
        "bangalore": "bengaluru",
        "gurgaon": "gurugram",
        "bombay": "mumbai",
        "madras": "chennai",
        "calcutta": "kolkata",
    }

    parts = location.split()

    return " ".join(
        aliases.get(part, part)
        for part in parts
    )


def normalize_url(url):
    """
    Normalize URLs for source comparison.
    """

    if not url:
        return ""

    parsed = urlparse(url.strip())

    return urlunparse((
        parsed.scheme.lower(),
        parsed.netloc.lower(),
        parsed.path.rstrip('/'),
        '',
        '',
        ''
    ))


# =====================================================
# FIND DUPLICATE JOBS
# =====================================================

def find_matching_job(title, company_name, location):
    normalized_title = normalize_job_title(title)
    normalized_company = normalize_company_name(company_name)
    normalized_location = normalize_location(location)

    if not normalized_title or not normalized_company or not normalized_location:
        return None

    candidates = Job.objects.filter(
        normalized_company=normalized_company,
        normalized_location=normalized_location,
    )

    best_match = None
    best_score = 0

    for job in candidates:
        score = fuzz.ratio(
            normalized_title,
            job.normalized_title
        )

        if score >= 90 and score > best_score:
            best_score = score
            best_match = job

    return best_match


# =====================================================
# VALIDATE JOB DATA
# =====================================================

def validate_job_data(job_data):
    """
    Validate incoming job data before database insertion.
    """

    if not isinstance(job_data, dict):
        raise ValidationError(
            "Job data must be a dictionary."
        )

    required_fields = [
        "title",
        "company_name",
        "job_type",
        "application_url",
        "source",
    ]

    for field in required_fields:

        value = job_data.get(field)

        if not isinstance(value, str) or not value.strip():

            raise ValidationError(
                f"'{field}' is required and cannot be empty."
            )

    # Validate application URL

    parsed_url = urlparse(
        job_data["application_url"]
    )

    if (
        parsed_url.scheme not in ["http", "https"]
        or not parsed_url.netloc
    ):

        raise ValidationError(
            "Invalid application URL."
        )

    # Validate job type

    valid_job_types = [
        "INTERNSHIP",
        "FULL_TIME",
        "PART_TIME",
        "CONTRACT",
    ]

    if job_data["job_type"] not in valid_job_types:

        raise ValidationError(
            "Invalid job type."
        )

    # Validate experience level

    valid_experience_levels = [
        "INTERN",
        "FRESHER",
        "ENTRY_LEVEL",
        "EXPERIENCED",
        "UNKNOWN",
    ]

    experience = job_data.get(
        "experience_level",
        "FRESHER"
    )

    if experience not in valid_experience_levels:

        raise ValidationError(
            "Invalid experience level."
        )

        # Validate skills

    skill_fields = [
        "required_skills",
        "preferred_skills",
        "contextual_skills",
    ]

    for field in skill_fields:

        skills = job_data.get(field, [])

        if not isinstance(skills, list):

            raise ValidationError(
                f"{field} must be a list."
            )

    # Validate eligibility

    eligibility = job_data.get("eligibility", {})

    if not isinstance(eligibility, dict):

        raise ValidationError(
            "Eligibility must be a dictionary."
        )
# =====================================================
# SAFE RAW DATA CONVERSION
# =====================================================

def prepare_raw_data(job_data):
    """
    Convert datetime values into JSON-compatible strings.
    """

    return {
        key: value.isoformat()
        if hasattr(value, "isoformat")
        else value

        for key, value in job_data.items()
    }


# =====================================================
# AI JOB CLASSIFICATION
# =====================================================

def classify_incoming_job(title, description):
    """
    Classify job into a technical or non-technical category.
    """

    classification = classify_job(
        title=title,
        description=description
    )

    return {
        "category": classification["category"],
        "classification_confidence": classification["confidence"],
    }


# =====================================================
# MAIN JOB INGESTION SERVICE
# =====================================================

@transaction.atomic
def ingest_job(job_data):
    """
    Create a new canonical job or connect a source
    to an existing canonical job.
    """

    # Step 1: Validate incoming data

    validate_job_data(job_data)

    title = job_data["title"]

    company_name = job_data["company_name"]

    description = job_data.get("description", "")

    location = job_data.get("location", "")

    # Step 2: AI classification

    classification = classify_incoming_job(
        title,
        description
    )

    category = classification["category"]

    classification_confidence = classification[
        "classification_confidence"
    ]

    # Step 3: Find existing job
    # Always prioritize the original source ID.

    source_name = job_data["source"]
    source_job_id = job_data.get("source_job_id") or None

    existing_source = None

    if source_job_id:
        existing_source = JobSource.objects.filter(
            source_name=source_name,
            source_job_id=source_job_id
        ).select_related("job").first()

    if existing_source:
        existing_job = existing_source.job
    else:
        existing_job = find_matching_job(
            title,
            company_name,
            location
        )

    if existing_job:

        job = existing_job

        created = False

                # Update salary metadata when reliable values are available.

        salary_currency = job_data.get("salary_currency")
        salary_period = job_data.get("salary_period")

        update_fields = []

        salary_is_predicted = job_data.get("salary_is_predicted")

        if (
            salary_is_predicted is not None
            and job.salary_is_predicted is None
        ):
            job.salary_is_predicted = salary_is_predicted
            update_fields.append("salary_is_predicted")

        if salary_currency and salary_currency != "UNKNOWN":
            if job.salary_currency == "UNKNOWN":
                job.salary_currency = salary_currency
                update_fields.append("salary_currency")

        if salary_period and salary_period != "UNKNOWN":
            if job.salary_period == "UNKNOWN":
                job.salary_period = salary_period
                update_fields.append("salary_period")

        if update_fields:
            job.save(update_fields=update_fields)

        # Improve an existing uncertain classification
        # when a HIGH-confidence classification is available.

        if (
            classification_confidence == "HIGH"
            and (
                job.classification_confidence == "LOW"
                or job.category == "OTHER"
            )
        ):

            job.category = category

            job.classification_confidence = (
                classification_confidence
            )

            job.save(
                update_fields=[
                    "category",
                    "classification_confidence",
                    "updated_at",
                ]
            )

    else:

        # Step 4: Create new canonical job

        job = Job.objects.create(

            title=title,

normalized_title=normalize_job_title(title),

company_name=company_name,

normalized_company=normalize_company_name(company_name),

description=description,

location=location,

normalized_location=normalize_location(location),

            job_type=job_data["job_type"],

            experience_level=job_data.get(
                "experience_level",
                "FRESHER"
            ),

            category=category,

            classification_confidence=(
                classification_confidence
            ),

            required_skills=job_data.get(
                "required_skills",
                []
            ),
            preferred_skills=job_data.get(
    "preferred_skills",
    []
),

contextual_skills=job_data.get(
    "contextual_skills",
    []
),

           salary_min=job_data.get("salary_min"),

salary_max=job_data.get("salary_max"),

salary_currency=job_data.get("salary_currency", "UNKNOWN"),

salary_period=job_data.get("salary_period", "UNKNOWN"),

salary_is_predicted=job_data.get("salary_is_predicted"),

            eligibility=job_data.get(
                "eligibility",
                {}
            ),

            application_url=job_data["application_url"],

            source=job_data["source"],

            posted_at=job_data.get("posted_at"),

            deadline=job_data.get("deadline"),
        )

        created = True

    # Step 5: Register original source

    source_name = job_data["source"]

    source_job_id = job_data.get("source_job_id") or None

    raw_data = prepare_raw_data(job_data)

    if source_job_id:

        source = JobSource.objects.filter(
            source_name=source_name,
            source_job_id=source_job_id
        ).first()

        if source:

            if source.job_id != job.id:

                raise ValidationError(
                    "This source job ID is already linked "
                    "to a different canonical job."
                )

            source.source_url = job_data["application_url"]

            source.raw_data = raw_data

            source.save(
                update_fields=[
                    "source_url",
                    "raw_data",
                    "last_seen_at",
                ]
            )

            source_created = False

        else:

            JobSource.objects.create(
                job=job,
                source_name=source_name,
                source_job_id=source_job_id,
                source_url=job_data["application_url"],
                raw_data=raw_data,
            )

            source_created = True

    else:

        JobSource.objects.create(
            job=job,
            source_name=source_name,
            source_url=job_data["application_url"],
            raw_data=raw_data,
        )

        source_created = True

    # Step 6: Return ingestion result

    return {
        "job": job,
        "job_created": created,
        "source_created": source_created,
        "category": job.category,
        "classification_confidence": (
            job.classification_confidence
        ),
    }