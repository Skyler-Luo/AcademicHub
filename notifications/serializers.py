from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """通知序列化器"""
    # 关联文章信息
    related_article_title = serializers.CharField(
        source='related_article.title',
        read_only=True,
        allow_null=True
    )
    related_article_slug = serializers.CharField(
        source='related_article.slug',
        read_only=True,
        allow_null=True
    )
    
    # 关联评论信息
    related_comment_content = serializers.CharField(
        source='related_comment.content',
        read_only=True,
        allow_null=True
    )
    related_comment_author = serializers.CharField(
        source='related_comment.author.username',
        read_only=True,
        allow_null=True
    )
    
    # 前端兼容字段：message 映射到 content
    message = serializers.CharField(source='content', read_only=True)
    
    # 通知类型显示名称
    notification_type_display = serializers.CharField(
        source='get_notification_type_display',
        read_only=True
    )
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'content', 'message', 'notification_type', 'notification_type_display',
            'created_at', 'is_read',
            'related_article', 'related_article_title', 'related_article_slug',
            'related_comment', 'related_comment_content', 'related_comment_author'
        ]
        read_only_fields = ['id', 'created_at']


class AnnouncementRequestSerializer(serializers.Serializer):
    content = serializers.CharField()
    target = serializers.ChoiceField(choices=('all', 'selected'), default='all')
    user_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1, max_value=2**63 - 1),
        required=False,
    )

    def validate(self, attrs):
        if attrs['target'] == 'selected' and not attrs.get('user_ids'):
            raise serializers.ValidationError({'user_ids': '请至少选择一个用户'})
        return attrs
