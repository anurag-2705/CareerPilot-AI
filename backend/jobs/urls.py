from django.urls import path

from .views import (
    JobListView,
    JobDetailView,
    JobMatchView,
    CareerDashboardView,
    InterviewPreparationView,
)



urlpatterns = [

    # Job listing
    path(
        '',
        JobListView.as_view(),
        name='job-list'
    ),

    # AI job matching
    path(
        'matches/',
        JobMatchView.as_view(),
        name='job-matches'
    ),

    # Career Intelligence Dashboard
    path(
        'dashboard/',
        CareerDashboardView.as_view(),
        name='career-dashboard'
    ),

        # Personalized Interview Preparation
    path(
        'interview-preparation/',
        InterviewPreparationView.as_view(),
        name='interview-preparation'
    ),

    # Individual job details
    path(
        '<int:pk>/',
        JobDetailView.as_view(),
        name='job-detail'
    ),

]