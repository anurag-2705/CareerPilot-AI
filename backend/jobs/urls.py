from django.urls import path

from .views import (
    JobListView,
    JobDetailView,
    JobMatchView,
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

    # Individual job details
    path(
        '<int:pk>/',
        JobDetailView.as_view(),
        name='job-detail'
    ),

]