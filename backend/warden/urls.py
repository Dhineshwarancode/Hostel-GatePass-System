from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.warden_dashboard, name='warden_dashboard'),
    path('requests/', views.all_requests, name='warden_all_requests'),
    path('request/<int:pk>/', views.request_detail, name='warden_request_detail'),
    path('student/<int:pk>/', views.student_detail, name='warden_student_detail'),
    path('approve/<int:pk>/', views.approve_request, name='warden_approve'),
    path('reject/<int:pk>/', views.reject_request, name='warden_reject'),
]
