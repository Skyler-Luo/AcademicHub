from rest_framework import viewsets, status
from rest_framework import permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.contrib.auth import get_user_model
from .models import Notification
from .serializers import NotificationSerializer

CustomUser = get_user_model()


class NotificationViewSet(viewsets.ModelViewSet):
    """获取当前用户的通知"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的通知"""
        queryset = Notification.objects.filter(user=self.request.user).order_by('-created_at')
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
        content = request.data.get('content')
        target = request.data.get('target', 'all')
        user_ids = request.data.get('user_ids', [])
        
        if not content:
            return Response(
                {'error': '公告内容不能为空'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 获取目标用户
        if target == 'selected':
            # 指定用户
            if not user_ids:
                return Response(
                    {'error': '请至少选择一个用户'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            users = CustomUser.objects.filter(id__in=user_ids)
            if users.count() != len(user_ids):
                return Response(
                    {'error': '部分用户ID无效'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            # 所有用户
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
