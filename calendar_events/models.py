"""日程事件模型"""
from django.db import models
from django.utils import timezone

from accounts.models import CustomUser


class EventType(models.Model):
    """事件类型模型
    
    支持动态管理事件类型，如组会、研讨会、截止日期等
    """
    name = models.CharField(max_length=50, unique=True, verbose_name="类型名称")
    slug = models.SlugField(max_length=50, unique=True, verbose_name="类型标识")
    color = models.CharField(max_length=20, default='#409eff', verbose_name="显示颜色")
    description = models.CharField(max_length=200, blank=True, verbose_name="描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    sort_order = models.IntegerField(default=0, verbose_name="排序")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    
    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = "事件类型"
        verbose_name_plural = "事件类型"
    
    def __str__(self):
        return self.name


class Event(models.Model):
    """日程事件模型
    
    用于管理组会、研讨会、截止日期等实验室事件
    """
    title = models.CharField(max_length=200, verbose_name="标题")
    description = models.TextField(blank=True, verbose_name="描述")
    event_type = models.ForeignKey(
        EventType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='events',
        verbose_name="事件类型"
    )
    start_time = models.DateTimeField(verbose_name="开始时间")
    end_time = models.DateTimeField(null=True, blank=True, verbose_name="结束时间")
    location = models.CharField(max_length=200, blank=True, verbose_name="地点")
    creator = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='created_events',
        verbose_name="创建者"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    notify_on_create_sent = models.BooleanField(default=False, verbose_name="创建通知已发送")
    upcoming_notified_at = models.DateTimeField(null=True, blank=True, verbose_name="临近通知发送时间")
    
    class Meta:
        ordering = ['start_time']
        verbose_name = "日程事件"
        verbose_name_plural = "日程事件"
    
    def __str__(self):
        return self.title
