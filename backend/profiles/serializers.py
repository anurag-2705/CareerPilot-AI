import re

from django.utils import timezone
from rest_framework import serializers

from .models import StudentProfile


class StudentProfileSerializer(serializers.ModelSerializer):

    technical_skills = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False
    )

    preferred_roles = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False
    )

    preferred_locations = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False
    )

    class Meta:
        model = StudentProfile

        fields = [
            'id',
            'user',
            'college_name',
            'degree',
            'branch',
            'graduation_year',
            'cgpa',
            'experience_level',
            'technical_skills',
            'preferred_roles',
            'preferred_locations',
            'expected_salary_min',
            'expected_salary_max',
            'preferred_salary_currency',
            'preferred_salary_period',
            'whatsapp_phone_number',
            'whatsapp_notifications_enabled',
            'whatsapp_opted_in_at',
            'linkedin_url',
            'github_url',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'user',
            'created_at',
            'updated_at',
            'whatsapp_opted_in_at',
        ]

    def validate_whatsapp_phone_number(self, value):
        if not value:
            return value

        if not re.fullmatch(r'\+[1-9]\d{7,14}', value):
            raise serializers.ValidationError(
                "Enter a valid international phone number, e.g. +919876543210."
            )

        return value

    def create(self, validated_data):
        if validated_data.get('whatsapp_notifications_enabled', False):
            validated_data['whatsapp_opted_in_at'] = timezone.now()

        return super().create(validated_data)

    def update(self, instance, validated_data):
        enabling_whatsapp = (
            validated_data.get('whatsapp_notifications_enabled', False)
            and not instance.whatsapp_notifications_enabled
        )

        if enabling_whatsapp:
            validated_data['whatsapp_opted_in_at'] = timezone.now()

        return super().update(instance, validated_data)

    def validate_cgpa(self, value):
        if value < 0 or value > 10:
            raise serializers.ValidationError(
                "CGPA must be between 0 and 10."
            )
        return value

    def validate(self, attrs):

        expected_min = attrs.get(
            'expected_salary_min',
            getattr(self.instance, 'expected_salary_min', None)
        )

        expected_max = attrs.get(
            'expected_salary_max',
            getattr(self.instance, 'expected_salary_max', None)
        )

        if expected_min is not None and expected_min < 0:
            raise serializers.ValidationError({
                'expected_salary_min':
                'Minimum expected salary cannot be negative.'
            })

        if expected_max is not None and expected_max < 0:
            raise serializers.ValidationError({
                'expected_salary_max':
                'Maximum expected salary cannot be negative.'
            })

        if (
            expected_min is not None
            and expected_max is not None
            and expected_min > expected_max
        ):
            raise serializers.ValidationError({
                'expected_salary_max':
                'Maximum salary must be greater than or equal to minimum salary.'
            })

        whatsapp_enabled = attrs.get(
            'whatsapp_notifications_enabled',
            getattr(self.instance, 'whatsapp_notifications_enabled', False)
        )

        whatsapp_phone = attrs.get(
            'whatsapp_phone_number',
            getattr(self.instance, 'whatsapp_phone_number', '')
        )

        if whatsapp_enabled and not whatsapp_phone:
            raise serializers.ValidationError({
                'whatsapp_phone_number':
                'A WhatsApp phone number is required to enable notifications.'
            })

        return attrs