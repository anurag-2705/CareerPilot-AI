# =====================================================
# IMPORTS
# =====================================================
from django.db import models
from django.db.models import F
from datetime import timedelta
from django.utils import timezone

from collections import Counter

from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from django.shortcuts import get_object_or_404



from .models import Job, IngestionLog
from .serializers import JobSerializer
from .pagination import JobPagination

from .matching_engine import (
    calculate_job_match,
    calculate_recommendation_rank,
)

from .career_readiness import (
    calculate_role_readiness,
    ROLE_SKILLS
)

from .matching_engine import normalize_skill_set

from .learning_roadmap import (
    generate_consolidated_roadmap,
    analyze_skill_demand,
    generate_career_improvement_plan
)

from profiles.models import StudentProfile
from .interview_preparation import (
    generate_personalized_interview_plan
)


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

        queryset = Job.objects.filter(
    is_active=True
).filter(
    models.Q(deadline__isnull=True) |
    models.Q(deadline__gte=timezone.now())
)

        params = self.request.query_params

        # CATEGORY FILTER
        category = params.get("category")
        if category:
            queryset = queryset.filter(category__iexact=category)

        # EXPERIENCE FILTER
        experience = params.get("experience_level")
        if experience:
            queryset = queryset.filter(
                experience_level__iexact=experience
            )

        # EXPERIENCE GROUP FILTER
        experience_group = params.get("experience_group")

        if experience_group:
            if experience_group.upper() == "FRESHER":
                queryset = queryset.filter(
            experience_level__in=[
                "INTERN",
                "FRESHER",
                "ENTRY_LEVEL"
            ]
        )

        # JOB TYPE FILTER
        job_type = params.get("job_type")
        if job_type:
            queryset = queryset.filter(
                job_type__iexact=job_type
            )



        # COMPANY FILTER
        company = params.get("company")
        if company:
            queryset = queryset.filter(
                company_name__icontains=company
            )

        # LOCATION FILTER
        location = params.get("location")
        if location:
            queryset = queryset.filter(
                location__icontains=location
            )

        # MINIMUM SALARY FILTER
        min_salary = params.get("min_salary")
        if min_salary:
            try:
                queryset = queryset.filter(
                    salary_max__gte=float(min_salary)
                )
            except ValueError:
                return queryset.none()

        # MAXIMUM SALARY FILTER
        max_salary = params.get("max_salary")
        if max_salary:
            try:
                queryset = queryset.filter(
                    salary_min__lte=float(max_salary)
                )
            except ValueError:
                return queryset.none()

        # FRESHNESS FILTER
        posted_within = params.get("posted_within")

        if posted_within:
            try:
                days = int(posted_within)

                if days not in [7, 15, 30]:
                    return queryset.none()

                cutoff_date = timezone.now() - timedelta(days=days)

                queryset = queryset.filter(
                    posted_at__gte=cutoff_date,
                    posted_at__lte=timezone.now()
                )

            except ValueError:
                return queryset.none()

        ordering = params.get("ordering")

        if ordering == "-salary_max":
            return queryset.order_by(
                F("salary_max").desc(nulls_last=True)
            )

        elif ordering == "salary_min":
            return queryset.order_by(
                F("salary_min").asc(nulls_last=True)
            )

        return queryset.order_by("-posted_at", "-id")

    def filter_queryset(self, queryset):

        queryset = super().filter_queryset(queryset)

        ordering = self.request.query_params.get("ordering")

        if ordering == "salary_min":
            queryset = queryset.order_by(
                F("salary_min").asc(nulls_last=True)
            )

        elif ordering == "-salary_max":
            queryset = queryset.order_by(
                F("salary_max").desc(nulls_last=True)
            )

        return queryset


# =====================================================
# 2. JOB DETAIL API
# =====================================================

class JobDetailView(generics.RetrieveAPIView):

    serializer_class = JobSerializer

    permission_classes = [IsAuthenticated]

    queryset = Job.objects.filter(
        is_active=True
    )


# =====================================================
# 3. AI JOB MATCHING API
# =====================================================

class JobMatchView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # ---------------------------------------------
        # GET STUDENT PROFILE
        # ---------------------------------------------

        profile = get_object_or_404(
            StudentProfile,
            user=request.user
        )

        # ---------------------------------------------
        # GET ALL ACTIVE JOBS
        # ---------------------------------------------

        jobs = Job.objects.filter(
            is_active=True
        )

        suitable_matches = []
        stretch_opportunities = []
        all_job_matches = []

        excluded_jobs_count = 0

        total_jobs_analyzed = jobs.count()

        # ---------------------------------------------
        # ANALYZE ALL ACTIVE JOBS
        # ---------------------------------------------

        for job in jobs:

            match_result = calculate_job_match(
                profile,
                job
            )

            # -----------------------------------------
            # COLLECT ALL JOB MATCHES
            # -----------------------------------------

            all_job_matches.append({
                "job": {
                    "title": job.title
                },
                "match": {
                    "overall_score": match_result["overall_score"]
                }
            })

            # -----------------------------------------
            # SUITABLE MATCHES
            # -----------------------------------------

            if match_result["is_relevant"]:

                match_result["recommendation_type"] = (
                    "SUITABLE_MATCH"
                )

                suitable_matches.append({
                    "job": JobSerializer(job).data,
                    "match": match_result
                })

            # -----------------------------------------
            # STRETCH OPPORTUNITIES
            # -----------------------------------------

            elif (
                job.category != "NON_TECHNICAL"
                and job.experience_level == "EXPERIENCED"
                and match_result["experience_score"] == 0
                and (
                    match_result["role_score"] > 0
                    or match_result["skill_score"] >= 30
                )
            ):

                match_result["recommendation_type"] = (
                    "STRETCH_OPPORTUNITY"
                )

                match_result["is_relevant"] = True

                match_result["explanation"].append(
                    "This role requires more experience than your current profile indicates."
                )

                match_result["explanation"].append(
                    "Consider this a stretch opportunity, not a confirmed experience match."
                )

                stretch_opportunities.append({
                    "job": JobSerializer(job).data,
                    "match": match_result
                })

            else:

                excluded_jobs_count += 1


        # ---------------------------------------------
        # SORT RECOMMENDATIONS
        # ---------------------------------------------

        suitable_matches.sort(
        key=calculate_recommendation_rank,
        reverse=True
    )

        stretch_opportunities.sort(
            key=lambda item: item["match"]["overall_score"],
            reverse=True
        )

        # ---------------------------------------------
        # COMBINED RESULTS
        # ---------------------------------------------

        results = (
            suitable_matches
            + stretch_opportunities
        )

        # ---------------------------------------------
        # CONSOLIDATED LEARNING ROADMAP
        # ---------------------------------------------

        consolidated_learning_roadmap = (
            generate_consolidated_roadmap(results)
        )

        # ---------------------------------------------
        # INTELLIGENT SKILL DEMAND ANALYSIS
        # ---------------------------------------------

        skill_demand_analysis = analyze_skill_demand(
            jobs,
            profile.technical_skills,
            profile.preferred_roles
        )

        # ---------------------------------------------
        # CAREER READINESS ANALYSIS
        # ---------------------------------------------

        career_readiness = []

        for role in profile.preferred_roles:

            readiness = calculate_role_readiness(
                role,
                profile.technical_skills,
                skill_demand_analysis["skill_demand"],
                all_job_matches
            )

            career_readiness.append(readiness)

                # ---------------------------------------------
        # RANK ALL CAREER OPTIONS
        # ---------------------------------------------

        ranked_career_options = sorted(
            career_readiness,
            key=lambda item: item["readiness_score"],
            reverse=True
        )

        for rank, career in enumerate(
            ranked_career_options,
            start=1
        ):

            career["rank"] = rank

        # ---------------------------------------------
        # IDENTIFY BEST CAREER OPTION
        # ---------------------------------------------

        best_career_option = (
            ranked_career_options[0]
            if ranked_career_options else None
        )

        # ---------------------------------------------
        # CAREER-SPECIFIC IMPROVEMENT PLANS
        # ---------------------------------------------

        career_improvement_plans = []

        for role in profile.preferred_roles:

         improvement_plan = generate_career_improvement_plan(
        role,
        profile.technical_skills,
        skill_demand_analysis["skill_demand"]
             )

         career_improvement_plans.append(
        improvement_plan
    )

        # ---------------------------------------------
        # API RESPONSE
        # ---------------------------------------------

        return Response({

            "total_jobs_analyzed": total_jobs_analyzed,

            "total_relevant_jobs": len(results),

            "suitable_matches_count": len(
                suitable_matches
            ),

            "stretch_opportunities_count": len(
                stretch_opportunities
            ),

            "excluded_jobs_count": excluded_jobs_count,

            "suitable_matches": suitable_matches,

            "stretch_opportunities": stretch_opportunities,

            "results": results,

            "consolidated_learning_roadmap": (
                consolidated_learning_roadmap
            ),

            "skill_demand_analysis": skill_demand_analysis,

            "career_readiness": career_readiness,

"ranked_career_options": ranked_career_options,

"best_career_option": best_career_option,

"career_improvement_plans": career_improvement_plans

        })

    # =====================================================
# 4. CAREER INTELLIGENCE DASHBOARD API
# =====================================================

class CareerDashboardView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # ---------------------------------------------
        # REUSE EXISTING JOB MATCHING ENGINE
        # ---------------------------------------------

        match_response = JobMatchView().get(request)

        data = match_response.data

        profile = get_object_or_404(
    StudentProfile,
    user=request.user
)

        # ---------------------------------------------
        # CAREER READINESS OVERVIEW
        # ---------------------------------------------

        career_readiness = data["career_readiness"]

        best_career_option = data["best_career_option"]

        # ---------------------------------------------
        # AGGREGATE MISSING SKILLS
        # ---------------------------------------------

        missing_skill_counter = Counter()

        for role in career_readiness:

            for skill in role.get("missing_skills", []):

                missing_skill_counter[skill] += 1

        top_missing_skills = [
            {
                "skill": skill,
                "missing_across_roles": count
            }
            for skill, count in missing_skill_counter.most_common(10)
        ]

        # ---------------------------------------------
        # TOP INDUSTRY-DEMANDED SKILLS
        # ---------------------------------------------

        skill_demand = data["skill_demand_analysis"]["skill_demand"]

        top_demanded_skills = sorted(
            skill_demand,
            key=lambda item: item["demand_percentage"],
            reverse=True
        )[:10]

                # ---------------------------------------------
        # CAREER-FOCUSED LEARNING PRIORITIES
        # ---------------------------------------------

        learning_plan = data[
            "consolidated_learning_roadmap"
        ]["learning_plan"]

        # Get student's existing skills

        student_skills = normalize_skill_set(
            profile.technical_skills
        )

        # Collect skills required by preferred roles

        required_skills = set()

        for role in profile.preferred_roles:

            role_key = role.strip().lower()

            required_skills.update(
                ROLE_SKILLS.get(role_key, set())
            )

        # Identify missing career-relevant skills

        missing_career_skills = (
            required_skills - student_skills
        )

        # Filter general roadmap using career requirements

        learning_priorities = []

        for item in learning_plan:

            skill = item["skill"]

            normalized_skill = normalize_skill_set(
                [skill]
            )

            if normalized_skill.intersection(
                missing_career_skills
            ):

                learning_priorities.append(item)

        # Limit dashboard recommendations

        learning_priorities = learning_priorities[:5]

        # ---------------------------------------------
        # JOB STATISTICS
        # ---------------------------------------------

        job_statistics = {

            "total_jobs_analyzed": data["total_jobs_analyzed"],

            "total_relevant_jobs": data["total_relevant_jobs"],

            "suitable_matches": data["suitable_matches_count"],

            "stretch_opportunities": data[
                "stretch_opportunities_count"
            ],

            "excluded_jobs": data["excluded_jobs_count"]

        }

        # ---------------------------------------------
        # FINAL DASHBOARD RESPONSE
        # ---------------------------------------------

        return Response({

            "dashboard": {

                "best_career_option": best_career_option,

                "career_readiness": career_readiness,

                "career_path_count": len(career_readiness),

                "top_missing_skills": top_missing_skills,

                "top_demanded_skills": top_demanded_skills,

                "learning_priorities": learning_priorities,

                "job_statistics": job_statistics

            }

        })

    # =====================================================
# INTERVIEW PREPARATION API
# =====================================================

class InterviewPreparationView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        role = request.query_params.get("role")

        if not role:
            return Response({
                "success": False,
                "error": "Career role is required."
            }, status=400)

        profile = get_object_or_404(
            StudentProfile,
            user=request.user
        )

        jobs = Job.objects.filter(is_active=True)

        skill_demand_analysis = analyze_skill_demand(
            jobs,
            profile.technical_skills,
            [role]
        )

        preparation_plan = generate_personalized_interview_plan(
            role,
            profile.technical_skills,
            skill_demand_analysis["skill_demand"]
        )

        if not preparation_plan["success"]:
            return Response(
                preparation_plan,
                status=400
            )

        return Response({
            "success": True,
            "message": "Personalized interview preparation plan generated successfully.",
            "data": preparation_plan
        })

# =====================================================
# JOB SOURCE MONITORING API
# =====================================================

class JobSourceMonitoringView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        logs = IngestionLog.objects.all()

        summary = {
            "total_runs": logs.count(),
            "successful_runs": logs.filter(status="SUCCESS").count(),
            "partial_runs": logs.filter(status="PARTIAL").count(),
            "failed_runs": logs.filter(status="FAILED").count(),
            "total_fetched": sum(
                logs.values_list("fetched", flat=True)
            ),
            "total_created": sum(
                logs.values_list("created", flat=True)
            ),
            "total_duplicates": sum(
                logs.values_list("duplicates", flat=True)
            ),
            "total_failed": sum(
                logs.values_list("failed", flat=True)
            ),
            "average_duration_seconds": round(
    logs.filter(duration_seconds__gt=0).aggregate(
        average=models.Avg("duration_seconds")
    )["average"] or 0,
    2
),
        }

        sources = []

        for source_name in ["ADZUNA", "ARBEITNOW", "REMOTIVE"]:

            latest = logs.filter(
                source_name=source_name
            ).first()

            last_success = logs.filter(
    source_name=source_name,
    status="SUCCESS"
).first()

            sources.append({
                "source_name": source_name,
                "last_status": latest.status if latest else "NEVER_RUN",
                "last_run": latest.started_at if latest else None,
                "fetched": latest.fetched if latest else 0,
                "created": latest.created if latest else 0,
                "duplicates": latest.duplicates if latest else 0,
                "failed": latest.failed if latest else 0,
                "skipped": latest.skipped if latest else 0,
                "duration_seconds": latest.duration_seconds if latest else 0,
                "last_success": last_success.started_at if last_success else None
            })

        recent_runs = []

        for log in logs[:20]:

            recent_runs.append({
                "source_name": log.source_name,
                "status": log.status,
                "fetched": log.fetched,
                "created": log.created,
                "duplicates": log.duplicates,
                "failed": log.failed,
                "skipped": log.skipped,
                "started_at": log.started_at,
                "completed_at": log.completed_at,
                "error_message": log.error_message,
                "duration_seconds": log.duration_seconds,
            })

        return Response({
            "summary": summary,
            "sources": sources,
            "recent_runs": recent_runs,
        })