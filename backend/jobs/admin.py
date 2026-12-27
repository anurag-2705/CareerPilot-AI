from django.contrib import admin
from .models import Job, JobSource


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'company_name',
        'category',
        'classification_confidence',
        'job_type',
        'experience_level',
        'location',
        'is_active',
        'created_at',
    )

    search_fields = (
        'title',
        'company_name',
        'location',
        'description',
        'category',
    )

    list_filter = (
        'category',
        'classification_confidence',
        'job_type',
        'experience_level',
        'is_active',
        'created_at',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    ordering = ('-created_at',)

    list_per_page = 25


@admin.register(JobSource)
class JobSourceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'job',
        'source_name',
        'source_job_id',
        'is_active',
        'first_seen_at',
        'last_seen_at',
    )

    search_fields = (
        'job__title',
        'job__company_name',
        'source_name',
        'source_job_id',
    )

    list_filter = (
        'source_name',
        'is_active',
        'first_seen_at',
    )

    readonly_fields = (
        'first_seen_at',
        'last_seen_at',
    )

    list_per_page = 25