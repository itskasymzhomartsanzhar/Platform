from rest_framework import serializers
from .models import Notification, Broadcast


class NotificationSerializer(serializers.ModelSerializer):
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            'id',
            'type',
            'title',
            'message',
            'link',
            'is_read',
            'created_at',
            'read_at',
            'time_ago',
        ]
        read_only_fields = ['created_at', 'read_at']

    def get_time_ago(self, obj):
        from django.utils import timezone
        from datetime import timedelta

        now = timezone.now()
        diff = now - obj.created_at

        if diff < timedelta(minutes=1):
            return 'только что'
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            if minutes == 1:
                return '1 минуту назад'
            elif minutes < 5:
                return f'{minutes} минуты назад'
            else:
                return f'{minutes} минут назад'
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            if hours == 1:
                return '1 час назад'
            elif hours < 5:
                return f'{hours} часа назад'
            else:
                return f'{hours} часов назад'
        elif diff < timedelta(days=7):
            days = diff.days
            if days == 1:
                return '1 день назад'
            elif days < 5:
                return f'{days} дня назад'
            else:
                return f'{days} дней назад'
        elif diff < timedelta(days=30):
            weeks = diff.days // 7
            if weeks == 1:
                return '1 неделю назад'
            elif weeks < 5:
                return f'{weeks} недели назад'
            else:
                return f'{weeks} недель назад'
        else:
            return obj.created_at.strftime('%d.%m.%Y')


class BroadcastSerializer(serializers.ModelSerializer):

    class Meta:
        model = Broadcast
        fields = [
            'id',
            'title',
            'message',
            'type',
            'status',
            'recipients_count',
            'sent_count',
            'read_count',
            'created_at',
            'sent_at',
        ]
        read_only_fields = '__all__'
