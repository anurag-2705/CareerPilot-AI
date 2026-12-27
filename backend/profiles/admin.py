from django.contrib import admin
from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'college_name',
        'degree',
        'branch',
        'graduation_year',
        'cgpa',
        'experience_level',
    )

    search_fields = (
        'user__email',
        'college_name',
        'branch',
    )

    list_filter = (
        'degree',
        'experience_level',
        'graduation_year',
    )