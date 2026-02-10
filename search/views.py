"""全局搜索和统计视图"""
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from collections import defaultdict

from articles.models import Article, Category
from documents.models import Document
from comments.models import Comment
from accounts.models import CustomUser


class GlobalSearchView(APIView):
    """全局搜索 API
    
    支持跨 Article, Document 搜索
    返回按类型分组的结果
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """执行全局搜索
        
        Query Parameters:
            q: 搜索关键词 (必填)
            type: 内容类型筛选 (可选: article, document, 默认搜索全部)
            limit: 每种类型返回的最大数量 (可选, 默认10)
        """
        keyword = request.query_params.get('q', '').strip()
        content_type = request.query_params.get('type', '')
        limit = int(request.query_params.get('limit', 10))
        
        if not keyword:
            return Response({
                'error': '请输入搜索关键词',
                'articles': [],
                'documents': []
            }, status=status.HTTP_400_BAD_REQUEST)
        
        results = {
            'keyword': keyword,
            'articles': [],
            'documents': []
        }
        
        # 搜索文章
        if not content_type or content_type == 'article':
            articles = Article.objects.filter(
                Q(title__icontains=keyword) | 
                Q(body__icontains=keyword) |
                Q(summary__icontains=keyword),
                status='published'
            ).select_related('author', 'category')[:limit]
            
            results['articles'] = [
                {
                    'id': article.id,
                    'title': article.title,
                    'summary': article.summary,
                    'author': article.author.username,
                    'category': article.category.title if article.category else None,
                    'created_at': article.created_at,
                    'view_count': article.view_count,
                    'like_count': article.like_count,
                    'type': 'article'
                }
                for article in articles
            ]
        
        # 搜索文档
        if not content_type or content_type == 'document':
            documents = Document.objects.filter(
                Q(description__icontains=keyword) |
                Q(file__icontains=keyword)
            ).select_related('author')[:limit]
            
            results['documents'] = [
                {
                    'id': doc.id,
                    'file_name': doc.file.name.split('/')[-1] if doc.file else '',
                    'description': doc.description,
                    'file_type': doc.file_type,
                    'author': doc.author.username,
                    'upload_time': doc.upload_time,
                    'type': 'document'
                }
                for doc in documents
            ]
        
        # 计算总数
        results['total_count'] = (
            len(results['articles']) + 
            len(results['documents'])
        )
        
        return Response(results)


class DashboardView(APIView):
    """仪表盘统计 API
    
    返回社区活跃度统计数据
    """
    permission_classes = []  # 允许匿名访问
    
    def get(self, request):
        """获取仪表盘统计数据
        
        返回:
            - 文章总数、评论总数、活跃用户数
            - 热门文章排行
            - 最近活跃成员
            - 最新动态
        """
        now = timezone.now()
        week_ago = now - timedelta(days=30)
        
        # 基础统计
        article_count = Article.objects.filter(status='published').count()
        comment_count = Comment.objects.count()
        user_count = CustomUser.objects.count()
        document_count = Document.objects.count()
        
        # 活跃用户数 (过去30天有发文或评论的用户)
        active_user_ids = set(
            Article.objects.filter(created_at__gte=week_ago).values_list('author_id', flat=True)
        ) | set(
            Comment.objects.filter(created__gte=week_ago).values_list('author_id', flat=True)
        )
        active_users_count = len(active_user_ids)
        
        # 热门文章排行 (按浏览量排序，取前10)
        popular_articles = Article.objects.filter(
            status='published'
        ).select_related('author').order_by('-view_count')[:10]
        
        popular_articles_data = [
            {
                'id': article.id,
                'title': article.title,
                'author': article.author.username,
                'view_count': article.view_count,
                'like_count': article.like_count,
                'comment_count': article.comments.count()
            }
            for article in popular_articles
        ]
        
        # 最近活跃成员 (过去30天发文或评论最多的用户)
        recent_active_members = CustomUser.objects.annotate(
            recent_articles=Count(
                'articles',
                filter=Q(articles__created_at__gte=week_ago),
                distinct=True
            ),
            recent_comments=Count(
                'comments',
                filter=Q(comments__created__gte=week_ago),
                distinct=True
            ),
            total_articles=Count(
                'articles',
                filter=Q(articles__status='published'),
                distinct=True
            )
        ).filter(
            Q(recent_articles__gt=0) | Q(recent_comments__gt=0)
        ).order_by('-recent_articles', '-recent_comments')[:10]
        
        recent_members_data = [
            {
                'id': user.id,
                'username': user.username,
                'avatar': user.avatar.url if user.avatar else None,
                'article_count': user.recent_articles,
                'comment_count': user.recent_comments,
                'total_article_count': user.total_articles
            }
            for user in recent_active_members
        ]
        
        # 最新动态 (最新发布的文章和资源)
        latest_articles = Article.objects.filter(
            status='published'
        ).select_related('author').order_by('-published_at')[:5]
        
        latest_documents = Document.objects.select_related('author').order_by('-upload_time')[:5]
        
        latest_activities = []
        
        for article in latest_articles:
            latest_activities.append({
                'type': 'article',
                'id': article.id,
                'target_title': article.title,
                'user': {
                    'username': article.author.username,
                    'avatar': article.author.avatar.url if article.author.avatar else None
                },
                'created_at': article.published_at or article.created_at,
                'action': '发布了文章'
            })
        
        for doc in latest_documents:
            latest_activities.append({
                'type': 'document',
                'id': doc.id,
                'target_title': doc.file.name.split('/')[-1] if doc.file else '未知文件',
                'user': {
                    'username': doc.author.username,
                    'avatar': doc.author.avatar.url if doc.author.avatar else None
                },
                'created_at': doc.upload_time,
                'action': '上传了资源'
            })
        
        # 按时间排序
        latest_activities.sort(key=lambda x: x['created_at'], reverse=True)
        latest_activities = latest_activities[:10]
        
        return Response({
            'statistics': {
                'article_count': article_count,
                'comment_count': comment_count,
                'user_count': user_count,
                'document_count': document_count,
                'active_users': active_users_count
            },
            'popular_articles': popular_articles_data,
            'recent_members': recent_members_data,
            'latest_activities': latest_activities
        })



class AnalyticsView(APIView):
    """数据分析 API
    
    提供社区数据的可视化分析
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """获取分析数据
        
        Query Parameters:
            time_range: 时间范围 (7d, 30d, 90d, 365d, 默认30d)
            user_id: 用户ID (可选，管理员可查看任意用户，普通用户只能查看自己)
        
        返回:
            - stats: 统计卡片数据 (文章数、用户数、评论数、浏览量)
            - article_trend: 文章发布趋势
            - category_distribution: 分类分布
            - user_activity: 用户活跃度
            - top_articles: 热门文章排行
            - comment_stats: 评论互动统计
        """
        time_range = request.query_params.get('time_range', '30d')
        user_id = request.query_params.get('user_id')
        
        # 权限检查：普通用户只能查看自己的数据
        if user_id:
            user_id = int(user_id)
            if not request.user.is_staff and user_id != request.user.id:
                return Response(
                    {'error': '无权限查看其他用户的数据'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        # 解析时间范围
        days_map = {
            '7d': 7,
            '30d': 30,
            '90d': 90,
            '365d': 365
        }
        days = days_map.get(time_range, 30)
        
        now = timezone.now()
        start_date = now - timedelta(days=days)
        compare_start = start_date - timedelta(days=days)
        
        # 如果指定了用户，返回该用户的数据
        if user_id:
            return self._get_user_analytics(user_id, start_date, now, compare_start, days)
        
        # 否则返回全局数据
        return self._get_global_analytics(start_date, now, compare_start, days)
    
    def _get_global_analytics(self, start_date, end_date, compare_start, days):
        """获取全局分析数据"""
        # 统计卡片数据
        current_articles = Article.objects.filter(
            status='published',
            created_at__gte=start_date
        ).count()
        previous_articles = Article.objects.filter(
            status='published',
            created_at__gte=compare_start,
            created_at__lt=start_date
        ).count()
        
        current_users = CustomUser.objects.filter(
            date_joined__gte=start_date
        ).count()
        previous_users = CustomUser.objects.filter(
            date_joined__gte=compare_start,
            date_joined__lt=start_date
        ).count()
        
        current_comments = Comment.objects.filter(
            created__gte=start_date
        ).count()
        previous_comments = Comment.objects.filter(
            created__gte=compare_start,
            created__lt=start_date
        ).count()
        
        # 浏览量统计
        current_views = sum(
            Article.objects.filter(
                status='published',
                created_at__gte=start_date
            ).values_list('view_count', flat=True)
        )
        previous_views = sum(
            Article.objects.filter(
                status='published',
                created_at__gte=compare_start,
                created_at__lt=start_date
            ).values_list('view_count', flat=True)
        )
        
        # 计算趋势百分比
        def calculate_trend(current, previous):
            if previous == 0:
                return 100 if current > 0 else 0
            return round(((current - previous) / previous) * 100, 1)
        
        stats = {
            'article_count': Article.objects.filter(status='published').count(),
            'article_trend': calculate_trend(current_articles, previous_articles),
            'user_count': CustomUser.objects.count(),
            'user_trend': calculate_trend(current_users, previous_users),
            'comment_count': Comment.objects.count(),
            'comment_trend': calculate_trend(current_comments, previous_comments),
            'view_count': sum(Article.objects.filter(status='published').values_list('view_count', flat=True)),
            'view_trend': calculate_trend(current_views, previous_views)
        }
        
        # 文章发布趋势
        article_trend_data = self._get_article_trend(start_date, end_date, days)
        
        # 分类分布
        category_distribution = self._get_category_distribution()
        
        # 用户活跃度
        user_activity = self._get_user_activity(start_date, end_date, days)
        
        # 热门文章排行
        top_articles = self._get_top_articles()
        
        # 评论互动统计
        comment_stats = self._get_comment_stats(start_date, end_date, days)
        
        # 用户贡献对比
        user_comparison = self._get_user_comparison(start_date, end_date)
        
        # 标签词云
        tag_cloud = self._get_tag_cloud()
        
        return Response({
            'stats': stats,
            'article_trend': article_trend_data,
            'category_distribution': category_distribution,
            'user_activity': user_activity,
            'top_articles': top_articles,
            'comment_stats': comment_stats,
            'user_comparison': user_comparison,
            'tag_cloud': tag_cloud
        })
    
    def _get_user_analytics(self, user_id, start_date, end_date, compare_start, days):
        """获取指定用户的分析数据"""
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return Response(
                {'error': '用户不存在'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        from django.db.models import Sum
        
        # 用户统计数据
        user_articles = Article.objects.filter(author=user, status='published')
        user_comments = Comment.objects.filter(author=user)
        
        current_articles = user_articles.filter(created_at__gte=start_date).count()
        current_comments = user_comments.filter(created__gte=start_date).count()
        
        # 用户文章总浏览量
        total_views = sum(user_articles.values_list('view_count', flat=True))
        
        # 用户文章总点赞数
        total_likes = sum(user_articles.values_list('like_count', flat=True))
        
        # 用户文章总字数
        total_words = user_articles.aggregate(total=Sum('word_count'))['total'] or 0
        
        # 用户文章总收藏数
        from articles.models import ArticleFavorite
        total_favorites = ArticleFavorite.objects.filter(article__author=user).count()
        
        stats = {
            'article_count': user_articles.count(),
            'comment_count': user_comments.count(),
            'view_count': total_views,
            'like_count': total_likes,
            'word_count': total_words,
            'favorite_count': total_favorites,
            'user_info': {
                'id': user.id,
                'username': user.username,
                'avatar': user.avatar.url if user.avatar else None
            }
        }
        
        # 用户文章发布趋势
        article_trend_data = self._get_user_article_trend(user, start_date, end_date, days)
        
        # 用户文章分类分布
        category_distribution = self._get_user_category_distribution(user)
        
        # 用户活跃度（文章和评论）
        user_activity = self._get_single_user_activity(user, start_date, end_date, days)
        
        # 用户热门文章
        top_articles = self._get_user_top_articles(user)
        
        # 用户评论统计
        comment_stats = self._get_user_comment_stats(user, start_date, end_date, days)
        
        return Response({
            'stats': stats,
            'article_trend': article_trend_data,
            'category_distribution': category_distribution,
            'user_activity': user_activity,
            'top_articles': top_articles,
            'comment_stats': comment_stats,
            'is_user_analytics': True
        })
    
    def _get_article_trend(self, start_date, end_date, days):
        """获取文章发布趋势"""
        articles = Article.objects.filter(
            status='published',
            created_at__gte=start_date,
            created_at__lte=end_date
        ).values('created_at')
        
        # 根据时间范围选择合适的分组粒度
        if days > 90:
            # 超过90天，按月统计
            date_format = '%Y-%m'
            display_format = '%Y-%m'
        elif days > 30:
            # 30-90天，按周统计
            date_format = '%Y-W%W'
            display_format = '%m-%d'
        else:
            # 30天以内，按天统计
            date_format = '%Y-%m-%d'
            display_format = '%m-%d'
        
        # 按选定粒度分组统计
        date_counts = defaultdict(int)
        for article in articles:
            date_key = article['created_at'].strftime(date_format)
            date_counts[date_key] += 1
        
        # 生成完整时间序列
        dates = []
        counts = []
        
        if days > 90:
            # 按月生成
            current = start_date.replace(day=1)
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime('%Y-%m')
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                # 移动到下个月
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        else:
            # 按天生成
            current = start_date
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime(display_format)
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                current += timedelta(days=1)
        
        return {
            'dates': dates,
            'counts': counts
        }
    
    def _get_category_distribution(self):
        """获取分类分布"""
        categories = Category.objects.annotate(
            article_count=Count('articles', filter=Q(articles__status='published'))
        ).filter(article_count__gt=0).order_by('-article_count')[:10]
        distribution = [
            {
                'name': category.title,
                'value': category.article_count
            }
            for category in categories
        ]
        uncategorized_count = Article.objects.filter(
            status='published',
            category__isnull=True
        ).count()
        uncategorized_item = None
        if uncategorized_count > 0:
            uncategorized_item = {
                'name': '未分类',
                'value': uncategorized_count
            }
            distribution.append(uncategorized_item)
        sorted_distribution = sorted(distribution, key=lambda item: item['value'], reverse=True)
        top_distribution = sorted_distribution[:10]
        if uncategorized_item and uncategorized_item not in top_distribution:
            top_without_uncategorized = [item for item in sorted_distribution if item is not uncategorized_item][:9]
            return top_without_uncategorized + [uncategorized_item]
        return top_distribution
    
    def _get_user_activity(self, start_date, end_date, days):
        """获取用户活跃度"""
        # 根据时间范围选择合适的分组粒度
        if days > 90:
            date_format = '%Y-%m'
            display_format = '%Y-%m'
        elif days > 30:
            date_format = '%Y-W%W'
            display_format = '%m-%d'
        else:
            date_format = '%Y-%m-%d'
            display_format = '%m-%d'
        
        # 按选定粒度分组统计
        articles_by_date = defaultdict(int)
        comments_by_date = defaultdict(int)
        
        articles = Article.objects.filter(
            status='published',
            created_at__gte=start_date,
            created_at__lte=end_date
        ).values('created_at')
        
        for article in articles:
            date_key = article['created_at'].strftime(date_format)
            articles_by_date[date_key] += 1
        
        comments = Comment.objects.filter(
            created__gte=start_date,
            created__lte=end_date
        ).values('created')
        
        for comment in comments:
            date_key = comment['created'].strftime(date_format)
            comments_by_date[date_key] += 1
        
        # 生成完整时间序列
        dates = []
        article_counts = []
        comment_counts = []
        
        if days > 90:
            # 按月生成
            current = start_date.replace(day=1)
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime('%Y-%m')
                dates.append(display_key)
                article_counts.append(articles_by_date.get(date_key, 0))
                comment_counts.append(comments_by_date.get(date_key, 0))
                # 移动到下个月
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        else:
            # 按天生成
            current = start_date
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime(display_format)
                dates.append(display_key)
                article_counts.append(articles_by_date.get(date_key, 0))
                comment_counts.append(comments_by_date.get(date_key, 0))
                current += timedelta(days=1)
        
        return {
            'dates': dates,
            'articles': article_counts,
            'comments': comment_counts
        }
    
    def _get_top_articles(self):
        """获取热门文章排行"""
        articles = Article.objects.filter(
            status='published'
        ).order_by('-view_count')[:8]
        
        return {
            'titles': [article.title[:20] for article in articles],
            'views': [article.view_count for article in articles]
        }
    
    def _get_comment_stats(self, start_date, end_date, days):
        """获取评论互动统计"""
        # 根据时间范围选择合适的分组粒度
        if days > 90:
            date_format = '%Y-%m'
            display_format = '%Y-%m'
        elif days > 30:
            date_format = '%Y-W%W'
            display_format = '%m-%d'
        else:
            date_format = '%Y-%m-%d'
            display_format = '%m-%d'
        
        comments = Comment.objects.filter(
            created__gte=start_date,
            created__lte=end_date
        ).values('created')
        
        # 按选定粒度分组统计
        date_counts = defaultdict(int)
        for comment in comments:
            date_key = comment['created'].strftime(date_format)
            date_counts[date_key] += 1
        
        # 生成完整时间序列
        dates = []
        counts = []
        
        if days > 90:
            # 按月生成
            current = start_date.replace(day=1)
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime('%Y-%m')
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                # 移动到下个月
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        else:
            # 按天生成
            current = start_date
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime(display_format)
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                current += timedelta(days=1)
        
        return {
            'dates': dates,
            'counts': counts
        }

    
    def _get_user_article_trend(self, user, start_date, end_date, days):
        """获取用户文章发布趋势"""
        articles = Article.objects.filter(
            author=user,
            status='published',
            created_at__gte=start_date,
            created_at__lte=end_date
        ).values('created_at')
        
        # 根据时间范围选择合适的分组粒度
        if days > 90:
            date_format = '%Y-%m'
            display_format = '%Y-%m'
        elif days > 30:
            date_format = '%Y-W%W'
            display_format = '%m-%d'
        else:
            date_format = '%Y-%m-%d'
            display_format = '%m-%d'
        
        date_counts = defaultdict(int)
        for article in articles:
            date_key = article['created_at'].strftime(date_format)
            date_counts[date_key] += 1
        
        # 生成完整时间序列
        dates = []
        counts = []
        
        if days > 90:
            # 按月生成
            current = start_date.replace(day=1)
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime('%Y-%m')
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                # 移动到下个月
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        else:
            # 按天生成
            current = start_date
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime(display_format)
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                current += timedelta(days=1)
        
        return {
            'dates': dates,
            'counts': counts
        }
    
    def _get_user_category_distribution(self, user):
        """获取用户文章分类分布"""
        categories = Category.objects.annotate(
            article_count=Count('articles', filter=Q(
                articles__status='published',
                articles__author=user
            ))
        ).filter(article_count__gt=0).order_by('-article_count')[:10]
        distribution = [
            {
                'name': category.title,
                'value': category.article_count
            }
            for category in categories
        ]
        uncategorized_count = Article.objects.filter(
            status='published',
            author=user,
            category__isnull=True
        ).count()
        uncategorized_item = None
        if uncategorized_count > 0:
            uncategorized_item = {
                'name': '未分类',
                'value': uncategorized_count
            }
            distribution.append(uncategorized_item)
        sorted_distribution = sorted(distribution, key=lambda item: item['value'], reverse=True)
        top_distribution = sorted_distribution[:10]
        if uncategorized_item and uncategorized_item not in top_distribution:
            top_without_uncategorized = [item for item in sorted_distribution if item is not uncategorized_item][:9]
            return top_without_uncategorized + [uncategorized_item]
        return top_distribution
    
    def _get_single_user_activity(self, user, start_date, end_date, days):
        """获取单个用户的活跃度"""
        # 根据时间范围选择合适的分组粒度
        if days > 90:
            date_format = '%Y-%m'
            display_format = '%Y-%m'
        elif days > 30:
            date_format = '%Y-W%W'
            display_format = '%m-%d'
        else:
            date_format = '%Y-%m-%d'
            display_format = '%m-%d'
        
        articles_by_date = defaultdict(int)
        comments_by_date = defaultdict(int)
        
        articles = Article.objects.filter(
            author=user,
            status='published',
            created_at__gte=start_date,
            created_at__lte=end_date
        ).values('created_at')
        
        for article in articles:
            date_key = article['created_at'].strftime(date_format)
            articles_by_date[date_key] += 1
        
        comments = Comment.objects.filter(
            author=user,
            created__gte=start_date,
            created__lte=end_date
        ).values('created')
        
        for comment in comments:
            date_key = comment['created'].strftime(date_format)
            comments_by_date[date_key] += 1
        
        # 生成完整时间序列
        dates = []
        article_counts = []
        comment_counts = []
        
        if days > 90:
            # 按月生成
            current = start_date.replace(day=1)
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime('%Y-%m')
                dates.append(display_key)
                article_counts.append(articles_by_date.get(date_key, 0))
                comment_counts.append(comments_by_date.get(date_key, 0))
                # 移动到下个月
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        else:
            # 按天生成
            current = start_date
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime(display_format)
                dates.append(display_key)
                article_counts.append(articles_by_date.get(date_key, 0))
                comment_counts.append(comments_by_date.get(date_key, 0))
                current += timedelta(days=1)
        
        return {
            'dates': dates,
            'articles': article_counts,
            'comments': comment_counts
        }
    
    def _get_user_top_articles(self, user):
        """获取用户热门文章排行"""
        articles = Article.objects.filter(
            author=user,
            status='published'
        ).order_by('-view_count')[:8]
        
        return {
            'titles': [article.title[:20] for article in articles],
            'views': [article.view_count for article in articles]
        }
    
    def _get_user_comment_stats(self, user, start_date, end_date, days):
        """获取用户评论统计"""
        # 根据时间范围选择合适的分组粒度
        if days > 90:
            date_format = '%Y-%m'
            display_format = '%Y-%m'
        elif days > 30:
            date_format = '%Y-W%W'
            display_format = '%m-%d'
        else:
            date_format = '%Y-%m-%d'
            display_format = '%m-%d'
        
        comments = Comment.objects.filter(
            author=user,
            created__gte=start_date,
            created__lte=end_date
        ).values('created')
        
        date_counts = defaultdict(int)
        for comment in comments:
            date_key = comment['created'].strftime(date_format)
            date_counts[date_key] += 1
        
        # 生成完整时间序列
        dates = []
        counts = []
        
        if days > 90:
            # 按月生成
            current = start_date.replace(day=1)
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime('%Y-%m')
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                # 移动到下个月
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        else:
            # 按天生成
            current = start_date
            while current <= end_date:
                date_key = current.strftime(date_format)
                display_key = current.strftime(display_format)
                dates.append(display_key)
                counts.append(date_counts.get(date_key, 0))
                current += timedelta(days=1)
        
        return {
            'dates': dates,
            'counts': counts
        }
    
    def _get_user_comparison(self, start_date, end_date):
        """获取用户贡献对比数据
        
        返回 TOP 10 活跃用户的文章数量和总字数对比
        """
        from django.db.models import Sum
        
        # 获取所有用户的文章统计数据
        users = CustomUser.objects.annotate(
            article_count=Count('articles', filter=Q(
                articles__status='published',
                articles__created_at__gte=start_date,
                articles__created_at__lte=end_date
            ))
        ).filter(
            article_count__gt=0
        ).order_by('-article_count')[:10]
        
        usernames = []
        article_counts = []
        word_counts = []
        
        for user in users:
            # 计算该用户在时间范围内的文章总字数
            total_words = Article.objects.filter(
                author=user,
                status='published',
                created_at__gte=start_date,
                created_at__lte=end_date
            ).aggregate(total=Sum('word_count'))['total'] or 0
            
            usernames.append(user.username)
            article_counts.append(user.article_count)
            word_counts.append(total_words)
        
        return {
            'usernames': usernames,
            'article_counts': article_counts,
            'word_counts': word_counts
        }
    
    def _get_tag_cloud(self):
        """获取标签词云数据
        
        返回所有标签及其使用频率
        """
        from articles.models import Tag
        
        # 统计每个标签被使用的次数
        tags = Tag.objects.annotate(
            article_count=Count('articles', filter=Q(articles__status='published'))
        ).filter(article_count__gt=0).order_by('-article_count')[:50]  # 取前50个标签
        
        return [
            {
                'name': tag.text,
                'value': tag.article_count
            }
            for tag in tags
        ]
