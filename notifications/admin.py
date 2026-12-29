from django.contrib import admin

from .models import Announcement, Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """通知管理"""
    list_display = ['user', 'content', 'notification_type', 'created_at', 'is_read']
    search_fields = ['user__username', 'content']
    list_filter = ['notification_type', 'is_read']


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    """公告管理"""
    list_display = ['title', 'content', 'created_at']
    search_fields = ['title', 'content']

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if not change:
            obj.send_announcement_with_mentions()
