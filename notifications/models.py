from django.db import models
from django.utils import timezone
from accounts.models import CustomUser
import re


class Notification(models.Model):
    """通知模型"""
    TYPE_CHOICES = (
        ('comment', '评论'),
        ('reply', '回复'),
        ('announcement', '公告'),
        ('mention', '提及'),
        ('like', '点赞'),
        ('favorite', '收藏'),
        ('system', '系统通知'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="notifications", verbose_name="接收者")
    content = models.TextField(verbose_name="通知内容")
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="通知类型")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    is_read = models.BooleanField(default=False, verbose_name="已读")
    # 关联对象字段，用于点击跳转
    related_article = models.ForeignKey(
        'articles.Article',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='notifications',
        verbose_name="关联文章"
    )
    related_comment = models.ForeignKey(
        'comments.Comment',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='notifications',
        verbose_name="关联评论"
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = "通知"
        verbose_name_plural = "通知"

    def __str__(self):
        return f"通知给 {self.user.username} - {self.content[:20]}"

    def mark_as_read(self):
        """标记通知为已读"""
        self.is_read = True
        self.save()

    @classmethod
    def mark_multiple_as_read(cls, user):
        """批量标记用户的所有通知为已读"""
        cls.objects.filter(user=user, is_read=False).update(is_read=True)


class Announcement(models.Model):
    """公告模型"""
    title = models.CharField(max_length=100, verbose_name="标题")
    content = models.TextField(verbose_name="内容")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "公告"
        verbose_name_plural = "公告"

    def __str__(self):
        return self.title

    def send_notification(self):
        """发送公告通知给所有用户"""
        users = CustomUser.objects.all()
        notifications = [
            Notification(
                user=user,
                content=f"系统公告：{self.title} - {self.content}",
                notification_type='announcement'
            )
            for user in users
        ]
        Notification.objects.bulk_create(notifications)

    def send_announcement_with_mentions(self):
        """检查公告中是否有@用户或者@all，发送通知"""
        users = CustomUser.objects.all()
        notifications = []

        # 如果公告内容包含@all，发送通知给所有用户
        if '@all' in self.content:
            notifications.extend([
                Notification(
                    user=user,
                    content=f"系统公告：{self.title} - {self.content}",
                    notification_type='announcement'
                )
                for user in users
            ])

        # 检查公告中是否有@提及用户
        mentions = re.findall(r'@(\w+)', self.content)
        for mention in mentions:
            if mention != 'all':
                try:
                    user = CustomUser.objects.get(username=mention)
                    notifications.append(
                        Notification(
                            user=user,
                            content=f"您被@了：{self.content} (被 {mention} 提及)",
                            notification_type='mention'
                        )
                    )
                except CustomUser.DoesNotExist:
                    pass  # 如果用户不存在，忽略

        # 批量创建通知
        Notification.objects.bulk_create(notifications)
