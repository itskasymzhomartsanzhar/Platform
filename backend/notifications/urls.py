from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet, notification_stats

router = DefaultRouter()
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
    path('notifications/stats/', notification_stats, name='notification_stats'),
]
