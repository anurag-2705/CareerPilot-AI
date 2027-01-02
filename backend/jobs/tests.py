from io import StringIO
from django.core.management import call_command

from .learning_roadmap import generate_consolidated_roadmap
from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework.test import APITestCase
from rest_framework import status

from datetime import timedelta
from django.utils import timezone

from django.core.exceptions import ValidationError

from .models import Job, JobSource
from .services import ingest_job, normalize_company_name
from .relevance_classifier import classify_job
from profiles.models import StudentProfile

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


    def test_job_with_future_deadline_is_open(self):
        self.job.deadline = timezone.now() + timedelta(days=7)
        self.job.save()

        response = self.client.get("/api/v1/jobs/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["results"][0]["expiration_status"],
            "OPEN"
        )

    def test_job_with_past_deadline_is_excluded(self):
        self.job.deadline = timezone.now() - timedelta(days=1)
        self.job.save()

        response = self.client.get("/api/v1/jobs/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

    def test_job_without_deadline_has_no_deadline_status(self):
        self.job.deadline = None
        self.job.save()

        response = self.client.get("/api/v1/jobs/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["results"][0]["expiration_status"],
            "NO_DEADLINE"
        )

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

    def test_company_name_suffix_normalization(self):
        self.assertEqual(
            normalize_company_name("Google India Pvt Ltd"),
            normalize_company_name("Google India Private Limited"),
        )

        self.assertEqual(
            normalize_company_name("Google India Ltd"),
            normalize_company_name("Google India"),
        )

    def test_unrelated_job_titles_are_not_merged(self):
        ingest_job(self.job_data)

        duplicate_data = self.job_data.copy()
        duplicate_data["title"] = "Java Developer"
        duplicate_data["source_job_id"] = "test-job-007"

        result = ingest_job(duplicate_data)

        self.assertTrue(result["job_created"])
        self.assertEqual(Job.objects.count(), 2)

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

    def test_fuzzy_job_title_duplicate_detection(self):
        ingest_job(self.job_data)

        duplicate_data = self.job_data.copy()
        duplicate_data["title"] = "Python Developer Internship"
        duplicate_data["source_job_id"] = "test-job-006"

        result = ingest_job(duplicate_data)

        self.assertFalse(result["job_created"])
        self.assertEqual(Job.objects.count(), 1)

    def test_duplicate_job_detection_with_city_alias(self):

        ingest_job(self.job_data)

        duplicate_data = self.job_data.copy()
        duplicate_data["location"] = "Bengaluru"
        duplicate_data["source_job_id"] = "test-job-005"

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

    def test_existing_source_id_takes_priority_over_fuzzy_matching(self):

        first_result = ingest_job(self.job_data)

        second_data = self.job_data.copy()
        second_data["company_name"] = "Another Company"
        second_data["source_job_id"] = "test-job-008"

        second_result = ingest_job(second_data)

        incoming_data = second_data.copy()
        incoming_data["source_job_id"] = self.job_data["source_job_id"]

        result = ingest_job(incoming_data)

        self.assertEqual(
            result["job"].id,
            first_result["job"].id
        )

        self.assertFalse(result["job_created"])

        self.assertEqual(Job.objects.count(), 2)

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


    def test_salary_metadata_saved_for_new_job(self):

        job_data = self.job_data.copy()

        job_data["salary_min"] = 500000
        job_data["salary_max"] = 800000
        job_data["salary_currency"] = "INR"
        job_data["salary_period"] = "ANNUAL"

        result = ingest_job(job_data)

        job = result["job"]

        self.assertEqual(job.salary_min, 500000)
        self.assertEqual(job.salary_max, 800000)
        self.assertEqual(job.salary_currency, "INR")
        self.assertEqual(job.salary_period, "ANNUAL")


    def test_existing_salary_metadata_is_not_overwritten(self):

        job_data = self.job_data.copy()

        job_data["salary_currency"] = "EUR"
        job_data["salary_period"] = "MONTHLY"

        ingest_job(job_data)

        duplicate_data = job_data.copy()
        duplicate_data["source_job_id"] = "test-job-002"
        duplicate_data["salary_currency"] = "UNKNOWN"
        duplicate_data["salary_period"] = "UNKNOWN"

        result = ingest_job(duplicate_data)

        job = result["job"]

        self.assertEqual(job.salary_currency, "EUR")
        self.assertEqual(job.salary_period, "MONTHLY")


    def test_existing_unknown_salary_metadata_gets_updated(self):

        ingest_job(self.job_data)

        duplicate_data = self.job_data.copy()
        duplicate_data["source_job_id"] = "test-job-002"
        duplicate_data["salary_currency"] = "INR"
        duplicate_data["salary_period"] = "ANNUAL"

        result = ingest_job(duplicate_data)

        job = result["job"]

        self.assertEqual(job.salary_currency, "INR")
        self.assertEqual(job.salary_period, "ANNUAL")


    def test_predicted_salary_status_saved_for_new_job(self):

        job_data = self.job_data.copy()
        job_data["salary_is_predicted"] = True

        result = ingest_job(job_data)

        self.assertIs(
            result["job"].salary_is_predicted,
            True
        )


    def test_non_predicted_salary_status_saved_for_new_job(self):

        job_data = self.job_data.copy()
        job_data["salary_is_predicted"] = False

        result = ingest_job(job_data)

        self.assertIs(
            result["job"].salary_is_predicted,
            False
        )


    def test_unknown_salary_prediction_status_saved_for_new_job(self):

        job_data = self.job_data.copy()
        job_data["salary_is_predicted"] = None

        result = ingest_job(job_data)

        self.assertIsNone(
            result["job"].salary_is_predicted
        )


    def test_existing_salary_prediction_status_is_not_overwritten(self):

        job_data = self.job_data.copy()
        job_data["salary_is_predicted"] = True

        ingest_job(job_data)

        duplicate_data = job_data.copy()
        duplicate_data["source_job_id"] = "test-job-003"
        duplicate_data["salary_is_predicted"] = False

        result = ingest_job(duplicate_data)

        self.assertIs(
            result["job"].salary_is_predicted,
            True
        )
    def test_existing_unknown_salary_prediction_status_is_updated(self):

        job_data = self.job_data.copy()
        job_data["salary_is_predicted"] = None

        first_result = ingest_job(job_data)

        duplicate_data = job_data.copy()
        duplicate_data["source_job_id"] = "test-job-004"
        duplicate_data["salary_is_predicted"] = False

        result = ingest_job(duplicate_data)

        self.assertEqual(
            result["job"].id,
            first_result["job"].id
        )

        self.assertIs(
            result["job"].salary_is_predicted,
            False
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

# =====================================================
# JOB RECOMMENDATION API TESTS
# =====================================================

class JobRecommendationAPITests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="recommendation@example.com",
            password="Test-Password-123!"
        )

        self.client.force_authenticate(
            user=self.user
        )

        self.profile = StudentProfile.objects.create(
            user=self.user,
            college_name="Test College",
            degree="BTECH",
            branch="CSE AIML",
            experience_level="FRESHER",
            technical_skills=[
                "Python",
                "Django",
                "PostgreSQL",
                "Machine Learning"
            ],
            preferred_roles=[
                "Python Developer",
                "Software Developer",
                "AI/ML Engineer"
            ]
        )

        # Suitable job

        self.suitable_job = Job.objects.create(
            title="Python Developer Intern",
            company_name="Suitable Company",
            description="Python and Django development.",
            location="Remote",
            job_type="INTERNSHIP",
            experience_level="INTERN",
            category="SOFTWARE_DEVELOPMENT",
            classification_confidence="HIGH",
            required_skills=["Python", "Django"],
            application_url="https://example.com/suitable",
            source="MANUAL",
            is_active=True
        )

        # Stretch opportunity

        self.stretch_job = Job.objects.create(
            title="Senior Python Developer",
            company_name="Stretch Company",
            description="Develop applications using Python and Django.",
            location="Remote",
            job_type="FULL_TIME",
            experience_level="EXPERIENCED",
            category="SOFTWARE_DEVELOPMENT",
            classification_confidence="HIGH",
            required_skills=["Python", "Django"],
            application_url="https://example.com/stretch",
            source="MANUAL",
            is_active=True
        )

        # Non-technical job

        self.excluded_job = Job.objects.create(
            title="Customer Service Representative",
            company_name="Other Company",
            description="Handle customer queries.",
            location="Remote",
            job_type="FULL_TIME",
            experience_level="UNKNOWN",
            category="NON_TECHNICAL",
            classification_confidence="HIGH",
            required_skills=[],
            application_url="https://example.com/other",
            source="MANUAL",
            is_active=True
        )

    def get_recommendations(self):

        return self.client.get(
            "/api/v1/jobs/matches/"
        )

    def test_suitable_match_returned(self):

        response = self.get_recommendations()

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["suitable_matches_count"],
            1
        )

        match = response.data["suitable_matches"][0]

        self.assertEqual(
            match["job"]["id"],
            self.suitable_job.id
        )

        self.assertEqual(
            match["match"]["recommendation_type"],
            "SUITABLE_MATCH"
        )

    def test_stretch_opportunity_returned(self):

        response = self.get_recommendations()

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["stretch_opportunities_count"],
            1
        )

        match = response.data["stretch_opportunities"][0]

        self.assertEqual(
            match["job"]["id"],
            self.stretch_job.id
        )

        self.assertEqual(
            match["match"]["recommendation_type"],
            "STRETCH_OPPORTUNITY"
        )

    def test_non_technical_job_excluded(self):

        response = self.get_recommendations()

        recommended_ids = [
            item["job"]["id"]
            for item in response.data["results"]
        ]

        self.assertNotIn(
            self.excluded_job.id,
            recommended_ids
        )

    def test_recommendation_counts(self):

        response = self.get_recommendations()

        self.assertEqual(
            response.data["total_jobs_analyzed"],
            3
        )

        self.assertEqual(
            response.data["suitable_matches_count"],
            1
        )

        self.assertEqual(
            response.data["stretch_opportunities_count"],
            1
        )

        self.assertEqual(
            response.data["excluded_jobs_count"],
            1
        )

    def test_all_recommendations_have_correct_type(self):

        response = self.get_recommendations()

        for item in response.data["suitable_matches"]:

            self.assertEqual(
                item["match"]["recommendation_type"],
                "SUITABLE_MATCH"
            )

        for item in response.data["stretch_opportunities"]:

            self.assertEqual(
                item["match"]["recommendation_type"],
                "STRETCH_OPPORTUNITY"
            )

# =====================================================
# CONSOLIDATED LEARNING ROADMAP TESTS
# =====================================================

class ConsolidatedLearningRoadmapTests(TestCase):

    def test_duplicate_skills_are_removed(self):

        recommendations = [
            {
                "match": {
                    "prioritized_missing_skills": [
                        {"skill": "sql", "priority": "LOW"},
                        {"skill": "python", "priority": "HIGH"}
                    ]
                }
            },
            {
                "match": {
                    "prioritized_missing_skills": [
                        {"skill": "sql", "priority": "HIGH"},
                        {"skill": "docker", "priority": "MEDIUM"}
                    ]
                }
            }
        ]

        roadmap = generate_consolidated_roadmap(
            recommendations
        )

        self.assertEqual(
            roadmap["total_unique_skills"], 3
        )

        sql = next(
            item for item in roadmap["learning_plan"]
            if item["skill"] == "sql"
        )

        self.assertEqual(sql["priority"], "HIGH")

    def test_empty_recommendations(self):

        roadmap = generate_consolidated_roadmap([])

        self.assertEqual(
            roadmap["total_unique_skills"], 0
        )

        self.assertEqual(
            roadmap["total_estimated_days"], 0
        )

        self.assertEqual(
            roadmap["learning_plan"], []
        )

# =====================================================
# REAL-WORLD JOB CLASSIFICATION REGRESSION TESTS
# =====================================================

class RealWorldJobClassificationTests(SimpleTestCase):

    def test_embedded_systems_test_engineer(self):
        result = classify_job(
            "Senior Embedded Systems Test Engineer",
            "Develop automated test frameworks using Python "
            "and Robot Framework for firmware testing."
        )

        self.assertEqual(result["category"], "SOFTWARE_DEVELOPMENT")
        self.assertEqual(result["confidence"], "HIGH")

    def test_cloud_infrastructure_manager(self):
        result = classify_job(
            "IT & Cloud Manager",
            "Manage cloud hosting architecture, servers, "
            "network infrastructure and disaster recovery."
        )

        self.assertEqual(result["category"], "DEVOPS_CLOUD")
        self.assertEqual(result["confidence"], "HIGH")

    def test_legal_engineer_is_non_technical(self):
        result = classify_job(
            "Legal Engineer, Product Specialist",
            "Support law firms with AI product adoption, "
            "legal workflows and customer onboarding."
        )

        self.assertEqual(result["category"], "NON_TECHNICAL")
        self.assertEqual(result["confidence"], "HIGH")

    def test_product_development_data_intern(self):
        result = classify_job(
            "Product Development Intern",
            "Support data enrichment, data analysis, "
            "process optimization and data evaluation."
        )

        self.assertEqual(result["category"], "DATA_ANALYTICS")
        self.assertEqual(result["confidence"], "HIGH")

    def test_radar_navigation_engineer(self):
        result = classify_job(
            "Senior Radar Navigation Engineer",
            "Develop radar odometry, SLAM, radar-inertial "
            "state estimation and real-time 3D mapping."
        )

        self.assertEqual(result["category"], "AI_ML")
        self.assertEqual(result["confidence"], "HIGH")


class JobAutoDeactivationTests(TestCase):

    def create_job(self, deadline=None):
        return Job.objects.create(
            title="Python Developer",
            company_name="Test Company",
            description="Python developer job",
            job_type="FULL_TIME",
            application_url="https://example.com/apply",
            source="MANUAL",
            deadline=deadline,
            is_active=True,
        )

    def test_expired_job_is_deactivated(self):
        job = self.create_job(
            deadline=timezone.now() - timedelta(days=1)
        )

        call_command("deactivate_expired_jobs")

        job.refresh_from_db()
        self.assertFalse(job.is_active)

    def test_future_deadline_job_remains_active(self):
        job = self.create_job(
            deadline=timezone.now() + timedelta(days=7)
        )

        call_command("deactivate_expired_jobs")

        job.refresh_from_db()
        self.assertTrue(job.is_active)

    def test_job_without_deadline_remains_active(self):
        job = self.create_job(deadline=None)

        call_command("deactivate_expired_jobs")

        job.refresh_from_db()
        self.assertTrue(job.is_active)

    def test_dry_run_does_not_deactivate_job(self):
        job = self.create_job(
            deadline=timezone.now() - timedelta(days=1)
        )

        output = StringIO()

        call_command(
            "deactivate_expired_jobs",
            dry_run=True,
            stdout=output,
        )

        job.refresh_from_db()

        self.assertTrue(job.is_active)
        self.assertIn("DRY RUN", output.getvalue())