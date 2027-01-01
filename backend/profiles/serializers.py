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

            # Salary preferences
            'expected_salary_min',
            'expected_salary_max',
            'preferred_salary_currency',
            'preferred_salary_period',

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
        ]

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

        return attrs