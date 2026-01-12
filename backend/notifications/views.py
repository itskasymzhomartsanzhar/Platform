from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Notification, Broadcast
from .serializers import NotificationSerializer, BroadcastSerializer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())[:6]
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        notification = self.get_object()
        notification.mark_as_read()
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        unread_notifications = self.get_queryset().filter(is_read=False)
        count = unread_notifications.update(
            is_read=True,
            read_at=timezone.now()
        )
        return Response({
            'success': True,
            'marked_count': count,
            'message': f'Отмечено как прочитанное: {count} уведомлений'
        })

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return Response({
            'unread_count': count
        })

    @action(detail=False, methods=['delete'])
    def delete_all_read(self, request):
        deleted_count, _ = self.get_queryset().filter(is_read=True).delete()
        return Response({
            'success': True,
            'deleted_count': deleted_count,
            'message': f'Удалено {deleted_count} прочитанных уведомлений'
        })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def notification_stats(request):
    notifications = Notification.objects.filter(user=request.user)

    total_count = notifications.count()
    unread_count = notifications.filter(is_read=False).count()
    read_count = notifications.filter(is_read=True).count()

    
    type_stats = {}
    for notification_type, _ in Notification.TYPE_CHOICES:
        type_stats[notification_type] = notifications.filter(type=notification_type).count()

    return Response({
        'total': total_count,
        'unread': unread_count,
        'read': read_count,
        'by_type': type_stats
    })
