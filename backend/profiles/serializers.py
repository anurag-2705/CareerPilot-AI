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