from django.urls import path
from . import views

urlpatterns = [
    path('email/', views.send_email, name='send_email'),
    path('whatsapp/', views.send_whatsapp, name='send_whatsapp'),
]
