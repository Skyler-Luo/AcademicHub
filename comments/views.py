from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.db.models import Prefetch
import logging

from comments.models import Comment, CommentImage, CommentLike
from comments.serializers import CommentSerializer, CommentImageSerializer
from comments.permissions import IsOwnerOrAdminOrReadOnly

# 创建日志器
logger = logging.getLogger(__name__)


class CommentViewSet(viewsets.ModelViewSet):
    """评论视图集"""
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrAdminOrReadOnly]
    
    def get_queryset(self):
        """获取评论列表，支持按文章ID过滤并预取子回复（支持多层嵌套）"""
        # 预取子评论的子评论（三级评论）
        grandchildren_qs = Comment.objects.select_related('author', 'parent__author')\
            .prefetch_related('images')\
            .order_by('created')
        
        # 预取子评论（二级评论），并预取它们的子评论
        children_qs = Comment.objects.select_related('author', 'parent__author')\
            .prefetch_related('images')\
            .prefetch_related(Prefetch('children', queryset=grandchildren_qs))\
            .order_by('created')

        # 主查询集（顶层评论），预取子评论
        queryset = Comment.objects.select_related('author', 'article', 'parent__author')\
            .prefetch_related('images')\
            .prefetch_related(Prefetch('children', queryset=children_qs))

        # 同时兼容 article_id 和 article 两种查询参数
        article_id = self.request.query_params.get('article_id') or self.request.query_params.get('article')
        if article_id is not None:
            queryset = queryset.filter(article_id=article_id)

        # 列表接口仅返回顶层评论，由 Meta.ordering 控制倒序
        if getattr(self, 'action', None) == 'list':
            queryset = queryset.filter(parent__isnull=True)

        return queryset

        return queryset


    def create(self, request, *args, **kwargs):
        """重写创建方法，添加图片处理逻辑和详细日志"""
        logger.info(f"接收到评论创建请求")
        logger.info(f"请求数据键: {request.data.keys()}")
        
        # 检查上传的图片数据
        uploaded_images = request.data.get('uploaded_images', [])
        if uploaded_images:
            logger.info(f"请求包含 {len(uploaded_images)} 张图片")
            for i, img_data in enumerate(uploaded_images):
                sample = img_data[:100] + "..." if len(img_data) > 100 else img_data
                logger.info(f"图片 {i+1} 数据样本: {sample}")
        else:
            logger.info("请求不包含图片")
        
        # 调用父类的创建方法
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # 获取创建的评论实例并重新序列化以包含图片信息
        instance = serializer.instance
        instance.refresh_from_db()
        
        logger.info(f"评论创建成功，ID: {instance.id}")
        logger.info(f"评论关联的图片数量: {instance.images.count()}")
        
        # 重新序列化以确保包含所有关联数据
        response_serializer = self.get_serializer(instance)
        response_data = response_serializer.data
        
        logger.info(f"返回数据中的图片数量: {len(response_data.get('images', []))}")
        if response_data.get('images'):
            logger.info(f"图片数据: {response_data['images']}")
        
        headers = self.get_success_headers(response_data)
        return Response(response_data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        """执行创建，设置评论作者"""
        logger.info(f"保存评论, 作者: {self.request.user.username}")
        serializer.save(author=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """评论点赞/取消点赞端点
        
        如果用户未点赞，则创建点赞记录并增加点赞数
        如果用户已点赞，则删除点赞记录并减少点赞数
        点赞时通知评论作者
        """
        comment = self.get_object()
        user = request.user
        
        with transaction.atomic():
            like_exists = CommentLike.objects.filter(user=user, comment=comment).exists()
            
            if like_exists:
                # 取消点赞
                CommentLike.objects.filter(user=user, comment=comment).delete()
                comment.like_count = max(0, comment.like_count - 1)
                comment.save(update_fields=['like_count'])
                liked = False
                message = "取消点赞成功"
            else:
                # 添加点赞
                CommentLike.objects.create(user=user, comment=comment)
                comment.like_count += 1
                comment.save(update_fields=['like_count'])
                liked = True
                message = "点赞成功"
                
                # 通知评论作者（不通知自己）
                if comment.author != user:
                    from notifications.utils import create_or_update_like_notification
                    create_or_update_like_notification(
                        user=comment.author,
                        liker_username=user.username,
                        notification_type='like',
                        related_article=comment.article,
                        related_comment=comment
                    )
        
        return Response({
            'liked': liked,
            'like_count': comment.like_count,
            'message': message
        }, status=status.HTTP_200_OK)