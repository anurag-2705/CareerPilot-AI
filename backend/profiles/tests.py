from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from .models import StudentProfile

User = get_user_model()


class StudentProfileAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="student1@test.com",
            password="TestPassword@123"
        )

        self.client.force_authenticate(user=self.user)

        self.url = "/api/v1/profile/me/"

        self.profile_data = {
            "college_name": "Heritage Institute of Technology",
            "degree": "BTECH",
            "branch": "CSE AIML",
            "graduation_year": 2027,
            "cgpa": "6.50",
            "experience_level": "FRESHER",
            "technical_skills": ["Python", "Java", "Django"],
            "preferred_roles": ["AI/ML Engineer", "Data Analyst"],
            "preferred_locations": ["Kolkata", "Bengaluru"],
        }

    def test_create_profile(self):
        response = self.client.post(
            self.url,
            self.profile_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            StudentProfile.objects.filter(user=self.user).exists()
        )

    def test_get_profile(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["college_name"],
            "Heritage Institute of Technology"
        )

    def test_update_profile(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.patch(
            self.url,
            {"cgpa": "8.50"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["cgpa"], "8.50")

    def test_invalid_cgpa(self):
        response = self.client.post(
            self.url,
            {
                **self.profile_data,
                "cgpa": "11.00"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_duplicate_profile(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.post(
            self.url,
            self.profile_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

    def test_unauthenticated_access(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_valid_whatsapp_phone_number(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.patch(
            self.url,
            {
                "whatsapp_phone_number": "+919876543210",
                "whatsapp_notifications_enabled": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["whatsapp_notifications_enabled"])

    def test_invalid_whatsapp_phone_number(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.patch(
            self.url,
            {"whatsapp_phone_number": "9876543210"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_whatsapp_enabled_without_phone_number(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.patch(
            self.url,
            {"whatsapp_notifications_enabled": True},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_whatsapp_opt_in_timestamp_created(self):
        StudentProfile.objects.create(
            user=self.user,
            **self.profile_data
        )

        response = self.client.patch(
            self.url,
            {
                "whatsapp_phone_number": "+919876543210",
                "whatsapp_notifications_enabled": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.data["whatsapp_opted_in_at"])

    def test_whatsapp_notifications_can_be_disabled(self):
        StudentProfile.objects.create(
            user=self.user,
            whatsapp_phone_number="+919876543210",
            whatsapp_notifications_enabled=True,
            **self.profile_data
        )

        response = self.client.patch(
            self.url,
            {"whatsapp_notifications_enabled": False},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["whatsapp_notifications_enabled"])