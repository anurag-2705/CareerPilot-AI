from django.conf import settings
from django.db import models


class StudentProfile(models.Model):

    DEGREE_CHOICES = [
        ('BTECH', 'Bachelor of Technology'),
        ('BE', 'Bachelor of Engineering'),
        ('BSC', 'Bachelor of Science'),
        ('MTECH', 'Master of Technology'),
        ('MSC', 'Master of Science'),
        ('OTHER', 'Other'),
    ]

    EXPERIENCE_CHOICES = [
        ('FRESHER', 'Fresher'),
        ('INTERN', 'Intern'),
        ('EXPERIENCED', 'Experienced'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )

    college_name = models.CharField(
        max_length=255,
        blank=True
    )

    degree = models.CharField(
        max_length=20,
        choices=DEGREE_CHOICES,
        blank=True
    )

    branch = models.CharField(
        max_length=150,
        blank=True
    )

    graduation_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True
    )

    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        default='FRESHER'
    )

    technical_skills = models.JSONField(
        default=list,
        blank=True
    )

    preferred_roles = models.JSONField(
        default=list,
        blank=True
    )

    preferred_locations = models.JSONField(
        default=list,
        blank=True
    )

    SALARY_PERIOD_CHOICES = [
        ('ANNUAL', 'Annual'),
        ('MONTHLY', 'Monthly'),
        ('HOURLY', 'Hourly'),
    ]

    expected_salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    expected_salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    preferred_salary_currency = models.CharField(
        max_length=10,
        default='INR'
    )

    preferred_salary_period = models.CharField(
        max_length=10,
        choices=SALARY_PERIOD_CHOICES,
        default='ANNUAL'
    )

    linkedin_url = models.URLField(
        blank=True
    )

    github_url = models.URLField(
        blank=True
    )

        # WhatsApp Notification Preferences

    whatsapp_phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    whatsapp_notifications_enabled = models.BooleanField(
        default=False
    )

    whatsapp_opted_in_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - Student Profile"