from rest_framework import serializers
from django.utils import timezone
from .models import Job


class JobSerializer(serializers.ModelSerializer):

    freshness_status = serializers.SerializerMethodField()
    expiration_status = serializers.SerializerMethodField()

    def get_freshness_status(self, obj):
        if not obj.posted_at:
            return "UNKNOWN"

        age = (timezone.now() - obj.posted_at).days

        if age < 0:
            return "UPCOMING"
        elif age <= 7:
            return "VERY_RECENT"
        elif age <= 15:
            return "RECENT"
        elif age <= 30:
            return "ACTIVE"
        else:
            return "STALE"

    def get_expiration_status(self, obj):
        if not obj.deadline:
            return "NO_DEADLINE"

        if obj.deadline < timezone.now():
            return "EXPIRED"

        return "OPEN"

    class Meta:
        model = Job

        fields = [
            'id',
            'title',
            'company_name',
            'description',
            'location',
            'category',
            'classification_confidence',
            'job_type',
            'experience_level',
            'required_skills',
            'preferred_skills',
            'contextual_skills',
            'salary_min',
            'salary_max',
            'eligibility',
            'application_url',
            'source',
            'posted_at',
            'freshness_status',
            'expiration_status',
            'deadline',
            'is_active',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'category',
            'classification_confidence',
            'created_at',
            'updated_at',
            'freshness_status',
        ]