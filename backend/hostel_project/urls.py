from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/', include('accounts.urls')),
    path('api/student/', include('students.urls')),
    path('api/gatepass/', include('gatepass.urls')),
    path('api/warden/', include('warden.urls')),
    path('api/security/', include('security.urls')),
    path('api/chatbot/', include('chatbot.urls')),
    path('api/notify/', include('notifications.urls')),
    path('api/complaints/', include('complaints.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
