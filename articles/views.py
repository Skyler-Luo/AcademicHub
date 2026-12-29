from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import serializers, viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Count, Avg, Exists, OuterRef, Prefetch, Subquery
from django.db.models.functions import TruncMonth, TruncYear
from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
import os

from articles.models import Article, Category, Tag, CoverImage, ArticleLike, ArticleFavorite
from articles.serializers import (
    ArticleSerializer,
    ArticleDetailSerializer,
    CategorySerializer,
    CategoryDetailSerializer,
    TagSerializer,
    CoverImageSerializer,
)
from articles.permissions import IsAdminUserOrReadOnly, IsAuthorOrAdminOrReadOnly


def validate_image_upload(file):
    if not file:
        raise ValidationError({'detail': '请上传图片文件'})
    if file.size > 5 * 1024 * 1024:
        raise ValidationError({'detail': '图片大小不能超过 5MB'})
    try:
        serializers.ImageField().run_validation(file)
    except (ValidationError, DjangoValidationError):
        raise ValidationError({'detail': '请上传有效的图片文件'})


class CoverImageViewSet(viewsets.ModelViewSet):
    """封面图视图集"""
    queryset = CoverImage.objects.all()
    serializer_class = CoverImageSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    def create(self, request, *args, **kwargs):
        """上传封面图"""
        file = request.FILES.get('content') or request.FILES.get('file')
        
        validate_image_upload(file)

        # 创建封面图对象
        cover_image = CoverImage.objects.create(content=file)
        serializer = self.get_serializer(cover_image)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TagViewSet(viewsets.ModelViewSet):
    """标签视图集"""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = None

    def get_permissions(self):
        """根据不同操作返回不同权限"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUserOrReadOnly()]
        return [IsAuthenticatedOrReadOnly()]


class CategoryViewSet(viewsets.ModelViewSet):
    """分类视图集"""
    queryset = Category.objects.all()
    permission_classes = [IsAdminUserOrReadOnly]
    pagination_class = None

    def get_queryset(self):
        if self.action == 'list':
            return super().get_queryset()
        return super().get_queryset().prefetch_related(
            Prefetch('articles', queryset=Article.visible_to(self.request.user))
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return CategorySerializer
        else:
            return CategoryDetailSerializer


class ArticleViewSet(viewsets.ModelViewSet):
    """文章视图集，支持多维度过滤、搜索和排序"""
    queryset = Article.objects.all()

    def get_permissions(self):
        """根据不同操作返回不同权限"""
        if self.action in ['like', 'favorite', 'my', 'favorites']:
            return [IsAuthenticated()]
        elif self.action in ['create', 'update', 'partial_update', 'update_info', 'destroy']:
            return [IsAuthorOrAdminOrReadOnly()]
        return [IsAuthenticatedOrReadOnly()]

    # 根据不同操作选择不同的序列化器
    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleSerializer
        elif self.action in ['create', 'update', 'partial_update', 'update_info']:
            # 创建和更新使用 ArticleSerializer（允许写入body）
            return ArticleSerializer
        else:
            # 详情查看使用 ArticleDetailSerializer（包含body_html等额外字段）
            return ArticleDetailSerializer

    def get_serializer_context(self):
        """添加请求用户到序列化器上下文"""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        """获取文章详情并增加浏览量
        
        每次访问文章详情页时，浏览量自动增加 1
        """
        instance = self.get_object()
        # 增加浏览量
        instance.increment_views()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    # 过滤、搜索和排序功能
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'author', 'status', 'created_at', 'published_at']
    search_fields = ['title', 'summary', 'body', 'meta_keywords', 'meta_description']
    ordering_fields = ['created_at', 'published_at', 'view_count', 'like_count']
    ordering = ['-created_at', '-pk']

    def with_list_data(self, queryset):
        """批量查询列表需要的计数和当前用户的交互状态。"""
        queryset = queryset.annotate(
            list_comments=Count('comments', distinct=True),
            list_favorites=Count('favorites', distinct=True),
        )
        if self.request.user.is_authenticated:
            queryset = queryset.annotate(
                user_liked=Exists(ArticleLike.objects.filter(user=self.request.user, article=OuterRef('pk'))),
                user_favorited=Exists(ArticleFavorite.objects.filter(user=self.request.user, article=OuterRef('pk'))),
            )
        return queryset

    def get_queryset(self):
        """自定义查询集，支持多标签过滤"""
        queryset = Article.visible_to(self.request.user).select_related(
            'author', 'category', 'cover_image'
        ).prefetch_related('tags')
        
        # 支持通过逗号分隔的标签ID列表过滤
        tags_param = self.request.query_params.get('tags')
        if tags_param:
            try:
                # 解析标签ID列表 (例如: "1,2,3")
                tag_ids = [int(tid.strip()) for tid in tags_param.split(',') if tid.strip()]
                if tag_ids:
                    # 筛选包含任一标签的文章
                    queryset = queryset.filter(tags__id__in=tag_ids).distinct()
            except (ValueError, TypeError):
                pass  # 忽略无效的标签ID
        
        if self.action in ('list', 'my', 'favorites'):
            queryset = self.with_list_data(queryset)
        return queryset

    @action(detail=True, methods=['get'])
    def info(self, request, pk=None):
        """获取单个文章的详细信息"""
        try:
            article = self.get_object()
        except Article.DoesNotExist:
            raise NotFound("Article not found.")
        serializer = self.get_serializer(article)
        return Response(serializer.data)

    @action(detail=True, methods=['put'])
    def update_info(self, request, pk=None):
        """更新文章信息"""
        article = self.get_object()
        serializer = self.get_serializer(article, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """点赞/取消点赞文章
        
        如果用户已点赞，则取消点赞；否则添加点赞
        点赞时通知文章作者
        """
        article = self.get_object()
        user = request.user
        
        like, created = ArticleLike.objects.get_or_create(user=user, article=article)
        
        if not created:
            # 已存在点赞记录，取消点赞
            like.delete()
            # 更新点赞计数
            like_count = ArticleLike.objects.filter(article=article).count()
            Article.objects.filter(pk=article.pk).update(like_count=like_count)
            return Response({
                'liked': False,
                'like_count': like_count,
                'message': '已取消点赞'
            })
        else:
            # 新增点赞，更新点赞计数
            like_count = ArticleLike.objects.filter(article=article).count()
            Article.objects.filter(pk=article.pk).update(like_count=like_count)
            
            # 通知文章作者（不通知自己）
            if article.author != user:
                from notifications.utils import create_or_update_like_notification
                create_or_update_like_notification(
                    user=article.author,
                    liker_username=user.username,
                    notification_type='like',
                    related_article=article
                )
            
            return Response({
                'liked': True,
                'like_count': like_count,
                'message': '点赞成功'
            })

    @action(detail=True, methods=['post', 'delete'], permission_classes=[IsAuthenticated])
    def favorite(self, request, pk=None):
        """收藏/取消收藏文章
        
        如果用户已收藏，则取消收藏；否则添加收藏
        收藏时通知文章作者
        """
        article = self.get_object()
        user = request.user
        
        if request.method == 'DELETE':
            # 收藏列表只执行移除，重试或其他窗口已移除时也不会重新创建收藏。
            ArticleFavorite.objects.filter(user=user, article=article).delete()
            return Response({'favorited': False, 'message': '已取消收藏'})

        favorite, created = ArticleFavorite.objects.get_or_create(user=user, article=article)
        
        if not created:
            # 已存在收藏记录，取消收藏
            favorite.delete()
            return Response({
                'favorited': False,
                'message': '已取消收藏'
            })
        else:
            # 新增收藏
            # 通知文章作者（不通知自己）
            if article.author != user:
                from notifications.utils import create_and_push_notification
                create_and_push_notification(
                    user=article.author,
                    content=f"{user.username} 收藏了您的文章《{article.title}》",
                    notification_type='favorite',
                    related_article=article
                )
            
            return Response({
                'favorited': True,
                'message': '收藏成功'
            })

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my(self, request):
        """获取当前用户的文章列表
        
        支持按状态筛选 (status=draft/published)
        """
        queryset = self.get_queryset().filter(author=request.user).order_by('-created_at', '-pk')
        
        # 支持状态筛选
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = ArticleSerializer(page, many=True, context=self.get_serializer_context())
            return self.get_paginated_response(serializer.data)
        
        serializer = ArticleSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def favorites(self, request):
        """获取当前用户收藏的文章列表"""
        # 按本人收藏时间倒序，同一时间按文章编号稳定分页。
        saved = ArticleFavorite.objects.filter(user=request.user, article_id=OuterRef('pk'))
        queryset = self.get_queryset().filter(user_favorited=True).annotate(
            saved_at=Subquery(saved.values('created_at')[:1])
        ).order_by('-saved_at', '-pk')

        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = ArticleSerializer(page, many=True, context=self.get_serializer_context())
            return self.get_paginated_response(serializer.data)
        
        serializer = ArticleSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)
        
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated], 
            parser_classes=[MultiPartParser, FormParser], url_path='upload-image')
    def upload_image(self, request):
        """上传 Markdown 编辑器中的图片
        
        用于 Markdown 编辑器的图片上传功能
        返回图片的访问 URL（相对路径，便于前端代理）
        """
        file = request.FILES.get('image')
        
        validate_image_upload(file)

        # 使用 markdownx 的上传路径
        from django.core.files.storage import default_storage
        import uuid
        
        # 生成唯一文件名
        ext = os.path.splitext(file.name)[1]
        filename = f"{uuid.uuid4()}{ext}"
        filepath = os.path.join('markdownx', filename)
        
        # 保存文件
        saved_path = default_storage.save(filepath, file)
        
        # 返回相对路径 URL（前端会通过代理访问）
        file_url = settings.MEDIA_URL + saved_path
        
        return Response({
            'url': file_url,
            'filename': filename
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], url_path='statistics')
    def statistics(self, request):
        """获取文章统计数据，用于数据可视化"""
        # 文章状态统计
        status_stats = Article.objects.values('status').annotate(count=Count('id'))
        
        # 分类文章数量统计
        category_stats = Article.objects.values('category__title').annotate(count=Count('id'))
        
        # 标签使用频率统计
        tag_stats = Tag.objects.annotate(article_count=Count('articles')).values('text', 'article_count')
        
        # 文章月度发布趋势
        monthly_stats = (
            Article.objects.filter(status='published')
            .annotate(month=TruncMonth('published_at'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )
        
        # 浏览量和点赞数排名前10的文章
        popular_articles = (
            Article.objects.filter(status='published')
            .order_by('-view_count')[:10]
            .values('title', 'view_count', 'like_count')
        )
        
        # 作者发文统计
        author_stats = (
            Article.objects.values('author__username')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        
        # 平均互动数据
        avg_stats = {
            'avg_views': Article.objects.filter(status='published').aggregate(Avg('view_count'))['view_count__avg'],
            'avg_likes': Article.objects.filter(status='published').aggregate(Avg('like_count'))['like_count__avg'],
        }
        
        return Response({
            'status_stats': status_stats,
            'category_stats': category_stats,
            'tag_stats': tag_stats,
            'monthly_stats': monthly_stats,
            'popular_articles': popular_articles,
            'author_stats': author_stats,
            'avg_stats': avg_stats,
        })
