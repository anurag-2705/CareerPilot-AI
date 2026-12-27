from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import RegisterView

urlpatterns = [
    # User Registration
    path('register/', RegisterView.as_view(), name='register'),

    # User Login
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),

    # Refresh JWT Token
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]