from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_gatepass, name='gatepass_create'),
    path('my/', views.my_gatepasses, name='my_gatepasses'),
    path('history/', views.gatepass_history, name='gatepass_history'),
    path('<int:pk>/', views.gatepass_detail, name='gatepass_detail'),
    path('qrcode/<int:pk>/', views.gatepass_qrcode, name='gatepass_qrcode'),
    path('pdf/<int:pk>/', views.download_pdf, name='download_pdf'),
]
