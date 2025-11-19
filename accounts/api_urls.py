from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .api_views import (
    CustomTokenObtainPairView,
    ProfileAPIView,
    RegisterAPIView,
)

app_name = 'accounts_api'

urlpatterns = [
    path('auth/register/', RegisterAPIView.as_view(), name='register'),
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='refresh'),
    path('profile/', ProfileAPIView.as_view(), name='profile'),
]

