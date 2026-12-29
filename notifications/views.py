from rest_framework import mixins, viewsets, status
from rest_framework import permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.contrib.auth import get_user_model
from .models import Notification
from .serializers import AnnouncementRequestSerializer, NotificationSerializer

CustomUser = get_user_model()


class NotificationViewSet(mixins.DestroyModelMixin, viewsets.ReadOnlyModelViewSet):
    """获取当前用户的通知"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的通知"""
        queryset = Notification.objects.filter(user=self.request.user).select_related(
            'related_article', 'related_comment__author'
        ).order_by('-created_at', '-pk')
        # 支持未读筛选
        is_read = self.request.query_params.get('is_read')
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == 'true')
        return queryset

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """标记单个通知为已读"""
        notification = self.get_object()
        notification.mark_as_read()
        return Response({'status': 'success'})

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """标记所有通知为已读"""
        Notification.mark_multiple_as_read(request.user)
        return Response({'status': 'success'})

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """获取未读通知数量"""
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        return Response({'count': count})

    @action(detail=False, methods=['post'], permission_classes=[IsAdminUser])
    def create_announcement(self, request):
        """创建公告通知（仅管理员）
        
        发送公告给所有用户或指定用户
        
        请求参数:
        - content: 公告内容（必填）
        - target: 目标用户类型 'all'(所有用户) 或 'selected'(指定用户)，默认 'all'
        - user_ids: 指定用户ID列表（当 target='selected' 时必填）
        """
        serializer = AnnouncementRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        content = data['content']
        if data['target'] == 'selected':
            user_ids = data['user_ids']
            users = list(CustomUser.objects.filter(pk__in=user_ids))
            if len(users) != len(user_ids):
                return Response({'error': '部分用户ID无效或重复'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            users = CustomUser.objects.all()

        # 批量创建通知
        from .utils import bulk_create_and_push_notifications
        
        notifications_data = [
            {
                'user': user,
                'content': content,
                'notification_type': 'announcement'
            }
            for user in users
        ]
        
        created_notifications = bulk_create_and_push_notifications(notifications_data)
        
        return Response({
            'status': 'success',
            'message': f'公告已发送给 {len(created_notifications)} 位用户',
            'count': len(created_notifications)
        }, status=status.HTTP_201_CREATED)
