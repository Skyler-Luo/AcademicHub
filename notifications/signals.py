"""
通知信号处理

当评论创建时自动生成通知并通过 WebSocket 推送
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from comments.models import Comment
from accounts.models import CustomUser
from .utils import bulk_create_and_push_notifications
import re


@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    """当评论创建时，给文章作者、被回复者、提及的用户以及全体成员发送通知
    
    通知规则：
    1. 评论文章时，通知文章作者（Requirements 3.3）- 使用 comment 类型
    2. 回复评论时，通知被回复者（Requirements 3.4）- 使用 reply 类型
    3. @提及用户时，通知被提及的用户
    4. @all时，通知所有用户
    
    Requirements: 12.2 - 有新通知产生时通过 WebSocket 实时推送到用户客户端
    """
    # 忽略未使用的参数
    _ = sender
    
    if created:
        notifications_data = []
        notified_users = set()  # 记录已通知的用户，避免重复通知
        
        # 1. 回复评论时，通知被回复者（Requirements 3.4）- 使用 reply 类型
        if instance.parent and instance.parent.author != instance.author:
            parent_author = instance.parent.author
            if parent_author.id not in notified_users:
                notifications_data.append({
                    'user': parent_author,
                    'content': f"{instance.author.username} 回复了您的评论: {instance.content[:50]}",
                    'notification_type': 'reply',  # 使用 reply 类型
                    'related_article': instance.article,
                    'related_comment': instance
                })
                notified_users.add(parent_author.id)
        
        # 2. 评论文章时，通知文章作者（Requirements 3.3）- 使用 comment 类型
        # 如果是回复评论，也通知文章作者（除非文章作者就是被回复者或评论者）
        article_author = instance.article.author
        if article_author != instance.author and article_author.id not in notified_users:
            # 区分是直接评论还是回复中的评论
            if instance.parent:
                content = f"{instance.author.username} 在您的文章《{instance.article.title}》中回复了评论"
            else:
                content = f"{instance.author.username} 评论了您的文章《{instance.article.title}》: {instance.content[:50]}"
            
            notifications_data.append({
                'user': article_author,
                'content': content,
                'notification_type': 'comment',
                'related_article': instance.article,
                'related_comment': instance
            })
            notified_users.add(article_author.id)

        # 3. 检查评论中的@提及，发送通知给被提及的用户
        mentions = re.findall(r'@(\w+)', instance.content)
        all_users = None  # 延迟加载

        for mention in mentions:
            if mention == "all":  # 检测到@all时，给所有用户发送通知
                if all_users is None:
                    all_users = CustomUser.objects.exclude(id=instance.author.id)
                for user in all_users:
                    if user.id not in notified_users:
                        notifications_data.append({
                            'user': user,
                            'content': f"全体成员公告: {instance.content[:50]}",
                            'notification_type': 'mention',
                            'related_article': instance.article,
                            'related_comment': instance
                        })
                        notified_users.add(user.id)
            else:
                try:
                    user = CustomUser.objects.get(username=mention)
                    if user.id not in notified_users and user != instance.author:
                        notifications_data.append({
                            'user': user,
                            'content': f"您被@了：{instance.content[:50]}",
                            'notification_type': 'mention',
                            'related_article': instance.article,
                            'related_comment': instance
                        })
                        notified_users.add(user.id)
                except CustomUser.DoesNotExist:
                    pass  # 如果用户不存在，忽略

        # 批量创建通知并通过 WebSocket 推送
        if notifications_data:
            bulk_create_and_push_notifications(notifications_data)



@receiver(post_save, sender='notifications.Notification')
def push_notification_on_create(sender, instance, created, **kwargs):
    """当通知创建时，通过 WebSocket 推送给用户
    
    这个信号处理器确保所有通过 Notification.objects.create() 创建的通知
    都会被推送到 WebSocket
    
    注意：通过 bulk_create_and_push_notifications 创建的通知已经在那里推送了，
    所以这里需要避免重复推送。我们通过检查 kwargs 中的标记来实现。
    
    Requirements: 12.2 - 有新通知产生时通过 WebSocket 实时推送到用户客户端
    """
    # 忽略未使用的参数
    _ = sender
    
    # 如果是通过 bulk_create_and_push_notifications 创建的，跳过
    # 因为那个函数已经处理了推送
    if kwargs.get('raw', False):
        return
    
    if created:
        # 检查是否已经通过其他方式推送过
        # 使用一个简单的标记来避免重复推送
        if not getattr(instance, '_websocket_pushed', False):
            from .utils import send_notification_to_websocket
            send_notification_to_websocket(instance)
