from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('me/', views.me, name='me'),
    path('student_profile/', views.student_profile, name='student_profile'),
    path('warden_profile/', views.warden_profile, name='warden_profile'),
    path('security_profile/', views.security_profile, name='security_profile'),
]
