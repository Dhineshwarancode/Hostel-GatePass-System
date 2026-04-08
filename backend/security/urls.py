from django.urls import path
from . import views

urlpatterns = [
    path('scan/', views.scan_qr, name='security_scan'),
    path('logs/', views.security_logs, name='security_logs'),
]
