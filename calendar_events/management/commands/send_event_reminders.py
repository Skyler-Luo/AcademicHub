from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
from django.contrib.auth import get_user_model
from notifications.utils import bulk_create_and_push_notifications
from calendar_events.models import Event


class Command(BaseCommand):
    def handle(self, *args, **options):
        lead_minutes = getattr(settings, 'CALENDAR_EVENT_REMINDER_MINUTES', 30)
        now = timezone.now()
        window_end = now + timedelta(minutes=lead_minutes)

        events = Event.objects.filter(
            start_time__gte=now,
            start_time__lte=window_end,
            upcoming_notified_at__isnull=True
        )

        if not events.exists():
            return

        CustomUser = get_user_model()
        recipients = list(CustomUser.objects.filter(is_active=True))
        if not recipients:
            Event.objects.filter(id__in=events.values_list('id', flat=True)).update(upcoming_notified_at=now)
            return

        for event in events:
            event_time = timezone.localtime(event.start_time).strftime('%Y-%m-%d %H:%M')
            location_text = f"，地点 {event.location}" if event.location else ""
            content = f"日程即将开始（{lead_minutes}分钟内）：{event.title}，时间 {event_time}{location_text}"

            notifications_data = [
                {
                    'user': user,
                    'content': content,
                    'notification_type': 'system'
                }
                for user in recipients
            ]

            bulk_create_and_push_notifications(notifications_data)
            Event.objects.filter(id=event.id).update(upcoming_notified_at=now)
