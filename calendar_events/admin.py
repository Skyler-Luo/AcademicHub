"""日程事件后台管理"""
from django.contrib import admin

from .models import Event, EventType


@admin.register(EventType)
class EventTypeAdmin(admin.ModelAdmin):
    """事件类型管理"""
    list_display = ['name', 'slug', 'color', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'slug', 'description']
    list_editable = ['sort_order', 'is_active']
    ordering = ['sort_order', 'id']


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    """日程事件管理"""
    list_display = ['title', 'event_type', 'start_time', 'end_time', 'location', 'creator', 'created_at']
    list_filter = ['event_type', 'start_time', 'creator']
    search_fields = ['title', 'description', 'location']
    date_hierarchy = 'start_time'
    ordering = ['start_time']
