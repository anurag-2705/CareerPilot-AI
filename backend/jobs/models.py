from django.db import models


class Job(models.Model):

    JOB_TYPE_CHOICES = [
        ('INTERNSHIP', 'Internship'),
        ('FULL_TIME', 'Full Time'),
        ('PART_TIME', 'Part Time'),
        ('CONTRACT', 'Contract'),
    ]

    EXPERIENCE_CHOICES = [
        ('INTERN', 'Intern'),
        ('FRESHER', 'Fresher'),
        ('ENTRY_LEVEL', 'Entry Level'),
        ('EXPERIENCED', 'Experienced'),
        ('UNKNOWN', 'Unknown'),
    ]

    CATEGORY_CHOICES = [
    ('AI_ML', 'AI / Machine Learning'),
    ('DATA_ANALYTICS', 'Data Analytics'),
    ('SOFTWARE_DEVELOPMENT', 'Software Development'),
    ('ENGINEERING', 'Engineering'),
    ('CYBERSECURITY', 'Cybersecurity'),
    ('DEVOPS_CLOUD', 'DevOps / Cloud'),
    ('IT_SUPPORT', 'IT Support'),
    ('NON_TECHNICAL', 'Non-Technical'),
    ('OTHER', 'Other'),
]

    CONFIDENCE_CHOICES = [
    ('HIGH', 'High'),
    ('MEDIUM', 'Medium'),
    ('LOW', 'Low'),
]

    title = models.CharField(max_length=255)

    normalized_title = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
    )

    company_name = models.CharField(max_length=255)

    normalized_company = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
    )

    normalized_location = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
    )

    description = models.TextField()

    location = models.CharField(max_length=255, blank=True)

    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES
    )

    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        default='FRESHER'
    )

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default='OTHER',
        db_index=True,
    )

    classification_confidence = models.CharField(
        max_length=10,
        choices=CONFIDENCE_CHOICES,
        default='LOW',
    )

    required_skills = models.JSONField(default=list, blank=True)

    preferred_skills = models.JSONField(default=list, blank=True)

    contextual_skills = models.JSONField(default=list, blank=True)

    SALARY_PERIOD_CHOICES = [
    ('ANNUAL', 'Annual'),
    ('MONTHLY', 'Monthly'),
    ('HOURLY', 'Hourly'),
    ('UNKNOWN', 'Unknown'),
]

    salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    salary_currency = models.CharField(
        max_length=10,
        default='UNKNOWN'
    )

    salary_period = models.CharField(
        max_length=10,
        choices=SALARY_PERIOD_CHOICES,
        default='UNKNOWN'
    )

    salary_is_predicted = models.BooleanField(
    null=True,
    blank=True,
    default=None
)

    eligibility = models.JSONField(default=dict, blank=True)

    application_url = models.URLField(max_length=1000)

    source = models.CharField(max_length=100)

    posted_at = models.DateTimeField(null=True, blank=True)

    deadline = models.DateTimeField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.company_name}"


class JobSource(models.Model):

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='sources'
    )

    source_name = models.CharField(max_length=100)

    source_job_id = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    source_url = models.URLField(max_length=1000)

    first_seen_at = models.DateTimeField(auto_now_add=True)

    last_seen_at = models.DateTimeField(auto_now=True)

    raw_data = models.JSONField(default=dict, blank=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['source_name', 'source_job_id'],
                name='unique_source_job_id'
            )
        ]

    def __str__(self):
        return f"{self.source_name} - {self.job.title}"

class IngestionLog(models.Model):

    STATUS_CHOICES = [
        ('RUNNING', 'Running'),
        ('SUCCESS', 'Success'),
        ('PARTIAL', 'Partial Success'),
        ('FAILED', 'Failed'),
    ]

    source_name = models.CharField(max_length=100, db_index=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='RUNNING',
        db_index=True,
    )

    fetched = models.PositiveIntegerField(default=0)
    created = models.PositiveIntegerField(default=0)
    duplicates = models.PositiveIntegerField(default=0)
    sources_created = models.PositiveIntegerField(default=0)
    failed = models.PositiveIntegerField(default=0)
    skipped = models.PositiveIntegerField(default=0)

    error_message = models.TextField(blank=True)

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.FloatField(default=0)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.source_name} - {self.status}"