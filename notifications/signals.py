"""
通知信号处理

当评论创建时自动生成通知并通过 WebSocket 推送
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from comments.models import Comment
from accounts.models import CustomUser
from .utils import bulk_create_and_push_notifications, extract_mentions, push_after_commit


@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    """回复、文章评论、提及依次处理，每人最多收到一条能打开的通知。"""
    if not created or kwargs.get('raw'):
        return

    article = instance.article
    author = instance.author
    notifications = []
    notified = {instance.author_id}

    def add(user, kind, content):
        if not user.is_active or user.pk in notified:
            return
        if not article.is_published() and user.pk != article.author_id and not user.is_superuser:
            return
        notifications.append({
            'user': user, 'content': content, 'notification_type': kind,
            'related_article': article, 'related_comment': instance,
        })
        notified.add(user.pk)

    if instance.parent_id:
        add(instance.parent.author, 'reply', f"{author.username} 回复了您的评论: {instance.content[:50]}")
        add(article.author, 'comment', f"{author.username} 在您的文章《{article.title}》中回复了评论")
    else:
        add(article.author, 'comment', f"{author.username} 评论了您的文章《{article.title}》: {instance.content[:50]}")

    mentions = extract_mentions(instance.content)
    if mentions:
        recipients = CustomUser.objects.filter(is_active=True)
        if not article.is_published():
            # 文章作者已在上面处理，其他普通读者无法查看草稿。
            recipients = recipients.filter(is_superuser=True)
        if 'all' in mentions:
            message = f"全体成员公告: {instance.content[:50]}"
        else:
            recipients = recipients.filter(username__in=mentions)
            message = f"您被@了：{instance.content[:50]}"
        for user in recipients:
            add(user, 'mention', message)

    if notifications:
        bulk_create_and_push_notifications(notifications)


@receiver(post_save, sender='notifications.Notification')
def push_notification_on_create(sender, instance, created, raw, using, **kwargs):
    """所有普通创建操作统一在事务提交后推送一次。"""
    if created and not raw:
        push_after_commit(instance, using=using)
