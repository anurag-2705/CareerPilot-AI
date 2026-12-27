from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from django.shortcuts import get_object_or_404

from .models import Job
from .serializers import JobSerializer
from .pagination import JobPagination
from .matching_engine import calculate_job_match

from profiles.models import StudentProfile


# =====================================================
# 1. JOB LIST API
# =====================================================

class JobListView(generics.ListAPIView):

    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = JobPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        'title',
        'company_name',
        'location',
        'description',
    ]

    ordering_fields = [
        'created_at',
        'posted_at',
        'salary_min',
        'salary_max',
    ]

    def get_queryset(self):

        queryset = Job.objects.filter(is_active=True)

        # Existing filters
        job_type = self.request.query_params.get('job_type')
        experience = self.request.query_params.get('experience')
        location = self.request.query_params.get('location')

        # AI classification filters
        category = self.request.query_params.get('category')
        confidence = self.request.query_params.get('confidence')

        if job_type:
            queryset = queryset.filter(
                job_type__iexact=job_type
            )

        if experience:
            queryset = queryset.filter(
                experience_level__iexact=experience
            )

        if location:
            queryset = queryset.filter(
                location__icontains=location
            )

        if category:
            queryset = queryset.filter(
                category__iexact=category
            )

        if confidence:
            queryset = queryset.filter(
                classification_confidence__iexact=confidence
            )

        return queryset.order_by('-created_at')


# =====================================================
# 2. JOB DETAIL API
# =====================================================

class JobDetailView(generics.RetrieveAPIView):

    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]

    queryset = Job.objects.filter(is_active=True)


# =====================================================
# 3. AI JOB MATCHING API
# =====================================================

class JobMatchView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        profile = get_object_or_404(
            StudentProfile,
            user=request.user
        )

        jobs = Job.objects.filter(is_active=True)

        matched_jobs = []

        total_jobs_analyzed = jobs.count()

        for job in jobs:

            match_result = calculate_job_match(profile, job)

            if match_result["is_relevant"]:

                matched_jobs.append({
                    "job": JobSerializer(job).data,
                    "match": match_result
                })

        matched_jobs.sort(
            key=lambda item: item["match"]["overall_score"],
            reverse=True
        )

        return Response({

            "total_jobs_analyzed": total_jobs_analyzed,

            "total_relevant_jobs": len(matched_jobs),

            "excluded_jobs_count": (
                total_jobs_analyzed - len(matched_jobs)
            ),

            "results": matched_jobs

        })