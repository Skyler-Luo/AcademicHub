from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.utils import timezone
from notifications.utils import bulk_create_and_push_notifications
from .models import Event


def format_event_time(event_time):
    return timezone.localtime(event_time).strftime('%Y-%m-%d %H:%M')


@receiver(post_save, sender=Event)
def notify_event_created(sender, instance, created, **kwargs):
    if kwargs.get('raw') or not created or instance.notify_on_create_sent:
        return

    CustomUser = get_user_model()
    recipients = CustomUser.objects.filter(is_active=True).exclude(id=instance.creator_id)
    event_time = format_event_time(instance.start_time)
    location_text = f"，地点 {instance.location}" if instance.location else ""
    content = f"新增日程：{instance.title}，时间 {event_time}{location_text}"

    notifications_data = [
        {
            'user': user,
            'content': content,
            'notification_type': 'system'
        }
        for user in recipients
    ]

    if notifications_data:
        bulk_create_and_push_notifications(notifications_data)

    Event.objects.filter(id=instance.id).update(notify_on_create_sent=True)
    instance.notify_on_create_sent = True
