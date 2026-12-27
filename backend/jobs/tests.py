from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework.test import APITestCase
from rest_framework import status

from django.core.exceptions import ValidationError

from .models import Job, JobSource
from .services import ingest_job
from .relevance_classifier import classify_job

User = get_user_model()


# =====================================================
# JOB API TESTS
# =====================================================

class JobAPITests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="jobtest@example.com",
            password="Use-A-Local-Test-Password-123!"
        )

        self.client.force_authenticate(user=self.user)

        self.job = Job.objects.create(
            title="Python Developer Intern",
            company_name="Test Company",
            description="Python and Django development.",
            location="Bangalore",
            job_type="INTERNSHIP",
            experience_level="INTERN",
            category="SOFTWARE_DEVELOPMENT",
            classification_confidence="HIGH",
            required_skills=["Python", "Django"],
            application_url="https://example.com/apply",
            source="MANUAL",
            is_active=True
        )

    def test_job_list_api(self):

        response = self.client.get("/api/v1/jobs/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

    def test_job_detail_api(self):

        response = self.client.get(
            f"/api/v1/jobs/{self.job.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_internship_filter(self):

        response = self.client.get(
            "/api/v1/jobs/?job_type=INTERNSHIP"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

    def test_search_filter(self):

        response = self.client.get(
            "/api/v1/jobs/?search=Python"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

    def test_unauthenticated_access(self):

        self.client.force_authenticate(user=None)

        response = self.client.get("/api/v1/jobs/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # NEW CATEGORY FILTER TEST

    def test_category_filter(self):

        response = self.client.get(
            "/api/v1/jobs/?category=SOFTWARE_DEVELOPMENT"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

    # NEW CONFIDENCE FILTER TEST

    def test_confidence_filter(self):

        response = self.client.get(
            "/api/v1/jobs/?confidence=HIGH"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

    # NEW COMBINED FILTER TEST

    def test_combined_category_and_experience_filter(self):

        response = self.client.get(
            "/api/v1/jobs/?category=SOFTWARE_DEVELOPMENT&experience=INTERN"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)


# =====================================================
# JOB INGESTION TESTS
# =====================================================

class JobIngestionTests(TestCase):

    def setUp(self):

        self.job_data = {
            "title": "Python Developer Intern",
            "company_name": "Test Company",
            "description": "Python and Django development.",
            "location": "Bangalore",
            "job_type": "INTERNSHIP",
            "experience_level": "INTERN",
            "required_skills": ["Python", "Django"],
            "application_url": "https://example.com/apply",
            "source": "MANUAL",
            "source_job_id": "test-job-001",
        }

    def test_valid_job_ingestion(self):

        result = ingest_job(self.job_data)

        self.assertTrue(result["job_created"])
        self.assertTrue(result["source_created"])

        self.assertEqual(Job.objects.count(), 1)
        self.assertEqual(JobSource.objects.count(), 1)

    def test_duplicate_job_detection(self):

        ingest_job(self.job_data)

        duplicate_data = self.job_data.copy()

        duplicate_data["title"] = "PYTHON DEVELOPER INTERN!"
        duplicate_data["company_name"] = "Test Company Ltd"
        duplicate_data["source_job_id"] = "test-job-002"

        result = ingest_job(duplicate_data)

        self.assertFalse(result["job_created"])
        self.assertEqual(Job.objects.count(), 1)

    def test_duplicate_source_prevention(self):

        ingest_job(self.job_data)

        result = ingest_job(self.job_data)

        self.assertFalse(result["job_created"])
        self.assertFalse(result["source_created"])

        self.assertEqual(Job.objects.count(), 1)
        self.assertEqual(JobSource.objects.count(), 1)

    def test_missing_required_field(self):

        invalid_data = self.job_data.copy()

        del invalid_data["title"]

        with self.assertRaises(ValidationError):
            ingest_job(invalid_data)

        self.assertEqual(Job.objects.count(), 0)

    def test_invalid_application_url(self):

        invalid_data = self.job_data.copy()

        invalid_data["application_url"] = "javascript:alert(1)"

        with self.assertRaises(ValidationError):
            ingest_job(invalid_data)

        self.assertEqual(Job.objects.count(), 0)

    # NEW CLASSIFICATION STORAGE TEST

    def test_classification_saved_during_ingestion(self):

        result = ingest_job(self.job_data)

        job = result["job"]

        self.assertEqual(
            job.category,
            "SOFTWARE_DEVELOPMENT"
        )

        self.assertEqual(
            job.classification_confidence,
            "HIGH"
        )

    # NEW CLASSIFICATION RESULT TEST

    def test_classification_returned_from_ingestion(self):

        result = ingest_job(self.job_data)

        self.assertEqual(
            result["category"],
            "SOFTWARE_DEVELOPMENT"
        )

        self.assertEqual(
            result["classification_confidence"],
            "HIGH"
        )


# =====================================================
# AI RELEVANCE CLASSIFIER TESTS
# =====================================================

class JobClassificationTests(TestCase):

    def test_ai_ml_classification(self):

        result = classify_job(
            "Machine Learning Engineer",
            "Build machine learning models using Python and TensorFlow."
        )

        self.assertEqual(
            result["category"],
            "AI_ML"
        )

        self.assertEqual(
            result["confidence"],
            "HIGH"
        )

    def test_software_development_classification(self):

        result = classify_job(
            "Python Developer",
            "Develop applications using Python and Django."
        )

        self.assertEqual(
            result["category"],
            "SOFTWARE_DEVELOPMENT"
        )

        self.assertEqual(
            result["confidence"],
            "HIGH"
        )

    def test_data_analytics_classification(self):

        result = classify_job(
            "Data Analyst",
            "Analyze business data and prepare reports."
        )

        self.assertEqual(
            result["category"],
            "DATA_ANALYTICS"
        )

        self.assertEqual(
            result["confidence"],
            "HIGH"
        )

    def test_non_technical_classification(self):

        result = classify_job(
            "Customer Service Representative",
            "Handle customer queries and provide support."
        )

        self.assertEqual(
            result["category"],
            "NON_TECHNICAL"
        )

        self.assertEqual(
            result["confidence"],
            "HIGH"
        )

    def test_unknown_job_classification(self):

        result = classify_job(
            "Operations Associate",
            "Manage daily business operations."
        )

        self.assertEqual(
            result["category"],
            "OTHER"
        )

        self.assertEqual(
            result["confidence"],
            "LOW"
        )

from django.test import SimpleTestCase
from .relevance_classifier import classify_job


class JobClassificationEdgeCaseTests(SimpleTestCase):

    def test_ai_ml_internship(self):
        result = classify_job("AI/ML Engineer Intern")
        self.assertEqual(result["category"], "AI_ML")

    def test_cybersecurity_analyst(self):
        result = classify_job("Cybersecurity Analyst")
        self.assertEqual(result["category"], "CYBERSECURITY")

    def test_devops_engineer(self):
        result = classify_job("DevOps Engineer")
        self.assertEqual(result["category"], "DEVOPS_CLOUD")

    def test_business_analyst(self):
        result = classify_job("Business Analyst")
        self.assertEqual(result["category"], "DATA_ANALYTICS")

    def test_ambiguous_job_title(self):
        result = classify_job("Operations Specialist")
        self.assertEqual(result["category"], "OTHER")

    def test_non_technical_job(self):
        result = classify_job("Customer Support Executive")
        self.assertEqual(result["category"], "NON_TECHNICAL")