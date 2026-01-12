from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
import os
from rest_framework import permissions, authentication  # type: ignore


admin.site.site_header = 'Панель управления'

urlpatterns = [
    path('secretadmin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('api/payments/', include('payments.urls')),
    path('api/', include('notifications.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)