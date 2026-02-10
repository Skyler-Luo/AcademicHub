from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('calendar_events', '0002_eventtype_alter_event_event_type'),
    ]

    operations = [
        migrations.AddField(
            model_name='event',
            name='notify_on_create_sent',
            field=models.BooleanField(default=False, verbose_name='创建通知已发送'),
        ),
        migrations.AddField(
            model_name='event',
            name='upcoming_notified_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='临近通知发送时间'),
        ),
    ]
