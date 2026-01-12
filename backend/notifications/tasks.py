from celery import shared_task
from django.db.models import Q
from django.utils import timezone
from .models import Broadcast


@shared_task
def send_scheduled_broadcasts():
    now = timezone.now()
    broadcasts = Broadcast.objects.filter(
        status='scheduled'
    ).filter(
        Q(scheduled_at__lte=now) | Q(scheduled_at__isnull=True)
    )

    for broadcast in broadcasts:
        broadcast.send()
