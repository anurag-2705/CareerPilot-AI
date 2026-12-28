from rest_framework import serializers
from .models import Job


class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = Job

        fields = [
            'id',
            'title',
            'company_name',
            'description',
            'location',

            # Job classification
            'category',
            'classification_confidence',

            # Job details
            'job_type',
            'experience_level',
            'required_skills',
            'preferred_skills',
            'contextual_skills',
            'salary_min',
            'salary_max',
            'eligibility',

            # Application details
            'application_url',
            'source',
            'posted_at',
            'deadline',
            'is_active',

            # Timestamps
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'category',
            'classification_confidence',
            'created_at',
            'updated_at',
        ]