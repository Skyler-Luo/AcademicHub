from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.utils.urls import remove_query_param
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.db.models import Prefetch, Q
from AcademicHub.pagination import StandardPagination
from articles.models import Article
from rest_framework import serializers

from comments.models import Comment, CommentLike
from comments.serializers import CommentSerializer
from comments.permissions import IsOwnerOrAdminOrReadOnly



class CommentPagination(StandardPagination):
    """通知可直接定位到包含指定评论或其顶级父评论的那一页。"""

    def get_page_number(self, request, paginator):
        focus = request.query_params.get('focus')
        article_id = request.query_params.get('article_id') or request.query_params.get('article')
        if not focus or not article_id or self.page_query_param in request.query_params:
            return super().get_page_number(request, paginator)

        target = serializers.IntegerField(min_value=1, max_value=2**63 - 1).run_validation(focus)
        candidates = Comment.objects.filter(
            article_id=article_id, article__in=Article.visible_to(request.user)
        )
        seen = set()
        while target and target not in seen:
            seen.add(target)
            row = candidates.filter(pk=target).values('parent_id', 'created').first()
            if not row:
                break
            if row['parent_id'] is None:
                newer = Q(created__gt=row['created']) | Q(created=row['created'], pk__gt=target)
                return paginator.object_list.filter(newer).count() // paginator.per_page + 1
            target = row['parent_id']
        return 1

    def get_paginated_response(self, data):
        response = super().get_paginated_response(data)
        response.data['page'] = self.page.number
        for key in ('next', 'previous'):
            if response.data[key]:
                response.data[key] = remove_query_param(response.data[key], 'focus')
        return response


class CommentViewSet(viewsets.ModelViewSet):
    """评论视图集"""
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    pagination_class = CommentPagination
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

        queryset = queryset.filter(article__in=Article.visible_to(self.request.user))

        # 同时兼容 article_id 和 article 两种查询参数
        article_id = self.request.query_params.get('article_id') or self.request.query_params.get('article')
        if article_id is not None:
            article_id = serializers.IntegerField(min_value=1, max_value=2**63 - 1).run_validation(article_id)
            queryset = queryset.filter(article_id=article_id)

        # 列表接口仅返回顶层评论，由 Meta.ordering 控制倒序
        if getattr(self, 'action', None) == 'list':
            queryset = queryset.filter(parent__isnull=True).order_by('-created', '-pk')

        return queryset

    def perform_create(self, serializer):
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