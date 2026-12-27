from django.contrib import admin
from .models import Resume


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'original_filename',
        'version',
        'is_active',
        'created_at',
    )

    search_fields = (
        'user__email',
        'original_filename',
    )

    list_filter = (
        'is_active',
        'created_at',
    )

    readonly_fields = (
        'extracted_text',
        'parsed_data',
        'created_at',
        'updated_at',
    )