"""全局搜索和统计视图"""
from django.db.models import Q, Count, Sum
from django.db.models.functions import Coalesce, TruncDate
from django.utils import timezone
from datetime import timedelta
from rest_framework import serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from collections import Counter

from articles.models import Article, ArticleFavorite, Tag
from documents.models import Document
from comments.models import Comment
from accounts.models import CustomUser


class SearchParameters(serializers.Serializer):
    limit = serializers.IntegerField(min_value=1, max_value=100, required=False)
    page_size = serializers.IntegerField(min_value=1, max_value=100, required=False)
    page = serializers.IntegerField(min_value=1, max_value=2**31 - 1, default=1)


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
        params = SearchParameters(data=request.query_params)
        params.is_valid(raise_exception=True)
        paging = params.validated_data
        limit = paging.get('limit', paging.get('page_size', 10))
        offset = (paging['page'] - 1) * limit
        
        if not keyword:
            return Response({
                'error': '请输入搜索关键词',
                'articles': [],
                'documents': []
            }, status=status.HTTP_400_BAD_REQUEST)
        
        results = {
            'keyword': keyword,
            'article_count': 0,
            'document_count': 0,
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
            ).select_related('author', 'category').order_by('-published_at', '-pk')
            results['article_count'] = articles.count()
            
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
                for article in articles[offset:offset + limit]
            ]
        
        # 搜索文档
        if not content_type or content_type == 'document':
            documents = Document.objects.filter(
                Q(description__icontains=keyword) |
                Q(file__icontains=keyword)
            ).select_related('author').order_by('-upload_time', '-pk')
            results['document_count'] = documents.count()
            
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
                for doc in documents[offset:offset + limit]
            ]
        
        results['total_count'] = results['article_count'] + results['document_count']
        results['has_more'] = max(results['article_count'], results['document_count']) > offset + limit

        return Response(results)


class DashboardView(APIView):
    """仪表盘统计 API
    
    返回社区活跃度统计数据
    """
    permission_classes = [IsAuthenticated]
    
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
            user_id = serializers.IntegerField(min_value=1, max_value=2**63 - 1).run_validation(user_id)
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
        
        # “最近 N 天”包含今天，按站点时区从第一天的零点算起。
        now = timezone.localtime()
        start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
        previous = start - timedelta(days=days)

        # 没有记录发布时间的旧数据沿用创建时间。
        articles = Article.objects.filter(status='published').annotate(
            posted=Coalesce('published_at', 'created_at')
        )
        comments = Comment.objects.filter(article__status='published')
        if user_id:
            try:
                user = CustomUser.objects.get(pk=user_id)
            except CustomUser.DoesNotExist:
                return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)
            articles = articles.filter(author=user)
            comments = comments.filter(author=user)

        period_articles = articles.filter(posted__range=(start, now))
        period_comments = comments.filter(created__range=(start, now))
        activity = self._activity(period_articles, period_comments, start.date(), now.date(), days)
        stats = articles.aggregate(
            article_count=Count('id'), view_count=Sum('view_count', default=0)
        )
        stats['comment_count'] = comments.count()
        top = list(articles.order_by('-view_count', '-pk').values_list('title', 'view_count')[:8])
        result = {
            'stats': stats,
            'article_trend': {'dates': activity['dates'], 'counts': activity['articles']},
            'comment_stats': {'dates': activity['dates'], 'counts': activity['comments']},
            'user_activity': activity,
            'category_distribution': self._category_distribution(articles),
            'top_articles': {'titles': [title[:20] for title, _ in top], 'views': [views for _, views in top]},
        }

        if user_id:
            stats.update(articles.aggregate(
                like_count=Sum('like_count', default=0), word_count=Sum('word_count', default=0)
            ))
            stats['favorite_count'] = ArticleFavorite.objects.filter(article__in=articles).count()
            stats['user_info'] = {
                'id': user.pk, 'username': user.username,
                'avatar': user.avatar.url if user.avatar else None,
            }
            result['is_user_analytics'] = True
        else:
            prior = articles.filter(posted__gte=previous, posted__lt=start).aggregate(
                articles=Count('pk'), views=Sum('view_count', default=0)
            )
            users = CustomUser.objects.aggregate(
                total=Count('pk'), current=Count('pk', filter=Q(date_joined__range=(start, now))),
                previous=Count('pk', filter=Q(date_joined__gte=previous, date_joined__lt=start))
            )
            stats.update({
                'user_count': users['total'],
                'user_trend': self._trend(users['current'], users['previous']),
                'article_trend': self._trend(sum(activity['articles']), prior['articles']),
                'comment_trend': self._trend(
                    sum(activity['comments']), comments.filter(created__gte=previous, created__lt=start).count()
                ),
                'view_trend': self._trend(
                    period_articles.aggregate(total=Sum('view_count', default=0))['total'], prior['views']
                ),
            })
            result['user_comparison'] = self._user_comparison(period_articles)
            result['tag_cloud'] = self._get_tag_cloud()

        return Response(result)

    @staticmethod
    def _trend(current, previous):
        if not previous:
            return 100 if current else 0
        return round((current - previous) / previous * 100, 1)

    @staticmethod
    def _activity(articles, comments, start, end, days):
        """所有图表共用同一组日期。每个自然周或月份只输出一次。"""
        def bucket(day):
            if days > 90:
                return day.replace(day=1)
            if days > 30:
                return day - timedelta(days=day.weekday())
            return day

        def counts_by_period(queryset, field):
            rows = queryset.order_by().values(day=TruncDate(field)).annotate(total=Count('pk'))
            totals = Counter()
            for row in rows:
                totals[bucket(row['day'])] += row['total']
            return totals

        article_counts = counts_by_period(articles, 'posted')
        comment_counts = counts_by_period(comments, 'created')
        periods = list(dict.fromkeys(bucket(start + timedelta(days=i)) for i in range((end - start).days + 1)))
        return {
            'dates': [max(start, day).strftime('%Y-%m' if days > 90 else '%m-%d') for day in periods],
            'articles': [article_counts[day] for day in periods],
            'comments': [comment_counts[day] for day in periods],
        }

    @staticmethod
    def _category_distribution(articles):
        rows = articles.order_by().values('category_id', 'category__title').annotate(
            total=Count('pk')
        ).order_by('-total', 'category_id')
        distribution = [
            {'name': row['category__title'] or '未分类', 'value': row['total']} for row in rows
        ]
        # 只显示前十类，保留未分类项。
        for item in distribution[10:]:
            if item['name'] == '未分类':
                return distribution[:9] + [item]
        return distribution[:10]

    @staticmethod
    def _user_comparison(articles):
        users = list(articles.values('author_id', 'author__username').annotate(
            article_count=Count('pk'), words=Sum('word_count', default=0)
        ).order_by('-article_count', 'author_id')[:10])
        return {
            'usernames': [user['author__username'] for user in users],
            'article_counts': [user['article_count'] for user in users],
            'word_counts': [user['words'] for user in users],
        }

    def _get_tag_cloud(self):
        """获取标签词云数据
        
        返回所有标签及其使用频率
        """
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
