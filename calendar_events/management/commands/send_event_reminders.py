import logging
from datetime import timedelta
from functools import partial

from django.core.mail import send_mass_mail
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.conf import settings
from django.contrib.auth import get_user_model
from notifications.utils import bulk_create_and_push_notifications
from calendar_events.models import Event


logger = logging.getLogger(__name__)


def send_reminder_emails(addresses, content):
    messages = [('AcademicHub 日程提醒', content, settings.DEFAULT_FROM_EMAIL, [address])
                for address in addresses]
    try:
        send_mass_mail(messages)
    except Exception:
        # 邮件服务故障不应中断后续日程或回滚已发出的站内通知。
        logger.exception('日程提醒邮件发送失败')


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

        emails = sorted({user.email.strip() for user in recipients if user.email and user.email.strip()})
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

            with transaction.atomic():
                # 并发执行时，仅成功更新未提醒状态的任务负责发送。
                claimed = Event.objects.filter(
                    pk=event.pk, start_time=event.start_time, upcoming_notified_at__isnull=True
                ).update(upcoming_notified_at=now)
                if claimed:
                    bulk_create_and_push_notifications(notifications_data)
                    if emails and settings.EMAIL_BACKEND != 'django.core.mail.backends.dummy.EmailBackend':
                        transaction.on_commit(partial(send_reminder_emails, emails, content))
