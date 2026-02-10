"""
通知工具函数

提供通知创建和 WebSocket 推送的辅助功能
"""
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


def send_notification_to_websocket(notification):
    """
    通过 WebSocket 推送通知给用户
    
    Args:
        notification: Notification 模型实例
    
    Requirements: 12.2 - 有新通知产生时通过 WebSocket 实时推送到用户客户端
    """
    channel_layer = get_channel_layer()
    if not channel_layer:
        return
    
    # 构建详细的通知数据
    notification_data = {
        'id': notification.id,
        'content': notification.content,
        'message': notification.content,  # 前端兼容字段
        'notification_type': notification.notification_type,
        'notification_type_display': notification.get_notification_type_display(),
        'is_read': notification.is_read,
        'created_at': notification.created_at.isoformat(),
        'related_article': notification.related_article_id,
        'related_article_title': notification.related_article.title if notification.related_article else None,
        'related_article_slug': notification.related_article.slug if notification.related_article else None,
        'related_comment': notification.related_comment_id,
        'related_comment_content': notification.related_comment.content[:50] if notification.related_comment else None,
        'related_comment_author': notification.related_comment.author.username if notification.related_comment else None,
    }
    
    # 用户的通知频道名称
    group_name = f'notification_user_{notification.user_id}'
    
    # 发送消息到用户的通知频道
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            'type': 'notification_message',
            'notification': notification_data
        }
    )


def create_and_push_notification(user, content, notification_type, 
                                  related_article=None, related_comment=None):
    """
    创建通知并通过 WebSocket 推送
    
    Args:
        user: 接收通知的用户
        content: 通知内容
        notification_type: 通知类型 (comment, reply, announcement, mention, like, favorite)
        related_article: 关联的文章（可选）
        related_comment: 关联的评论（可选）
    
    Returns:
        创建的 Notification 实例
    """
    from notifications.models import Notification
    
    notification = Notification.objects.create(
        user=user,
        content=content,
        notification_type=notification_type,
        related_article=related_article,
        related_comment=related_comment
    )
    
    # 通过 WebSocket 推送
    send_notification_to_websocket(notification)
    
    return notification


def bulk_create_and_push_notifications(notifications_data):
    """
    批量创建通知并通过 WebSocket 推送
    
    Args:
        notifications_data: 通知数据列表，每个元素是一个字典，包含:
            - user: 接收通知的用户
            - content: 通知内容
            - notification_type: 通知类型
            - related_article: 关联的文章（可选）
            - related_comment: 关联的评论（可选）
    
    Returns:
        创建的 Notification 实例列表
    """
    from notifications.models import Notification
    
    created_notifications = []
    
    for data in notifications_data:
        notification = Notification(
            user=data['user'],
            content=data['content'],
            notification_type=data['notification_type'],
            related_article=data.get('related_article'),
            related_comment=data.get('related_comment')
        )
        # 标记为已推送，避免 post_save 信号重复推送
        notification._websocket_pushed = True
        notification.save()
        created_notifications.append(notification)
        
        # 通过 WebSocket 推送
        send_notification_to_websocket(notification)
    
    return created_notifications


def create_or_update_like_notification(user, liker_username, notification_type, 
                                       related_article=None, related_comment=None):
    """
    创建或更新点赞通知（合并多人点赞）
    
    如果24小时内已有相同资源的点赞通知，则更新通知内容，合并显示多人点赞
    否则创建新通知
    
    Args:
        user: 接收通知的用户
        liker_username: 点赞者用户名
        notification_type: 通知类型 (like)
        related_article: 关联的文章（可选）
        related_comment: 关联的评论（可选）
    
    Returns:
        创建或更新的 Notification 实例
    """
    from notifications.models import Notification
    from django.utils import timezone
    from datetime import timedelta
    
    # 查找24小时内相同资源的未读点赞通知
    time_threshold = timezone.now() - timedelta(hours=24)
    
    existing_notification = Notification.objects.filter(
        user=user,
        notification_type='like',
        related_article=related_article,
        related_comment=related_comment,
        is_read=False,
        created_at__gte=time_threshold
    ).first()
    
    if existing_notification:
        # 更新现有通知
        # 解析现有内容，提取已点赞的用户
        content = existing_notification.content
        
        # 判断是否已经是合并格式
        if '等' in content and '人点赞了' in content:
            # 已经是合并格式，提取人数
            import re
            match = re.search(r'(\d+)人点赞了', content)
            if match:
                count = int(match.group(1)) + 1
                # 更新内容
                if related_comment:
                    existing_notification.content = f"{liker_username} 等{count}人点赞了您的评论"
                else:
                    article_title = related_article.title if related_article else "您的文章"
                    existing_notification.content = f"{liker_username} 等{count}人点赞了《{article_title}》"
        else:
            # 第一次合并，从单人变为多人
            if related_comment:
                existing_notification.content = f"{liker_username} 等2人点赞了您的评论"
            else:
                article_title = related_article.title if related_article else "您的文章"
                existing_notification.content = f"{liker_username} 等2人点赞了《{article_title}》"
        
        # 更新时间为最新
        existing_notification.created_at = timezone.now()
        existing_notification.save()
        
        # 通过 WebSocket 推送更新
        send_notification_to_websocket(existing_notification)
        
        return existing_notification
    else:
        # 创建新通知
        if related_comment:
            content = f"{liker_username} 点赞了您的评论: {related_comment.content[:50]}"
        else:
            article_title = related_article.title if related_article else "您的文章"
            content = f"{liker_username} 点赞了《{article_title}》"
        
        return create_and_push_notification(
            user=user,
            content=content,
            notification_type=notification_type,
            related_article=related_article,
            related_comment=related_comment
        )
