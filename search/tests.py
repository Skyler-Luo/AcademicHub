"""全局搜索和统计 API 测试套件"""
from datetime import datetime, timedelta
from unittest.mock import patch
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from hypothesis import given, strategies as st, settings
from hypothesis.extra.django import TestCase as HypothesisTestCase

from articles.models import Article, Category
from documents.models import Document
from comments.models import Comment

CustomUser = get_user_model()


class GlobalSearchTests(APITestCase):
    """全局搜索功能测试套件"""
    
    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='searchuser',
            password='Testpass123!',
            email='search@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='测试分类')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='Python 机器学习入门',
            body='这是一篇关于机器学习的文章',
            summary='机器学习入门教程',
            author=cls.user,
            category=cls.category,
            status='published'
        )
        cls.document = Document.objects.create(
            author=cls.user, file='research.pdf', description='使用 Python 进行深度学习研究'
        )

    def setUp(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    
    def test_search_without_keyword(self):
        """测试无关键词搜索返回错误"""
        url = reverse('global-search')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_search_articles(self):
        """测试搜索文章"""
        url = reverse('global-search') + '?q=Python'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('articles', response.data)
        self.assertGreater(len(response.data['articles']), 0)
    
    def test_search_documents(self):
        """测试搜索文档"""
        url = reverse('global-search') + '?q=深度学习'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('documents', response.data)
        self.assertGreater(len(response.data['documents']), 0)
    
    def test_search_by_type(self):
        """测试按类型筛选搜索"""
        url = reverse('global-search') + '?q=Python&type=article'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 只返回文章，其他类型为空
        self.assertGreater(len(response.data['articles']), 0)
        self.assertEqual(len(response.data['documents']), 0)
    
    def test_search_page_size_and_invalid_limits(self):
        url = reverse('global-search')
        Article.objects.create(title='Python', body='Python', author=self.user, status='published')
        pages = [self.client.get(url, {'q': 'Python', 'page_size': 1, 'page': n}).data for n in (1, 2)]
        self.assertEqual([page['total_count'] for page in pages], [3, 3])
        self.assertEqual([page['has_more'] for page in pages], [True, False])
        self.assertEqual((pages[0]['article_count'], pages[0]['document_count']), (2, 1))
        first, second = (page['articles'] for page in pages)
        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 1)
        self.assertNotEqual(first[0]['id'], second[0]['id'])
        for limit in ['bad', -1, 0, 101]:
            self.assertEqual(self.client.get(url, {'q': 'Python', 'limit': limit}).status_code, 400)

    def test_search_requires_auth(self):
        """测试搜索需要认证"""
        self.client.credentials()  # 清除认证
        url = reverse('global-search') + '?q=Python'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AnalyticsCalendarTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.now = datetime.fromisoformat('2026-01-02T03:00:00+08:00')
        cls.author = CustomUser.objects.create_user(username='writer')
        cls.other = CustomUser.objects.create_user(username='other')
        for index, days_ago in enumerate((0, 1, 3, 6, 7, 29, 30, 89, 90, 364, 365)):
            moment = cls.now - timedelta(days=days_ago, hours=2)
            article = Article.objects.create(
                title=f'Post {index}', body='Article body', author=cls.author,
                created_at=moment - timedelta(days=100), published_at=moment, status='published'
            )
            Comment.objects.create(article=article, author=cls.author, content='Reply', created=moment)
        Article.objects.create(title='Draft', body='hidden', author=cls.author, status='draft')

    def test_global_and_personal_charts_count_each_post_once_across_new_year(self):
        self.client.force_authenticate(self.author)
        with patch('search.views.timezone.now', return_value=self.now):
            for days, expected in [(7, 4), (30, 6), (90, 8), (365, 10)]:
                for extra in ({}, {'user_id': self.author.pk}):
                    response = self.client.get(reverse('analytics'), {'time_range': f'{days}d', **extra})
                    self.assertEqual(response.status_code, 200)
                    data = response.data
                    activity = data['user_activity']
                    self.assertEqual(sum(activity['articles']), expected)
                    self.assertEqual(sum(activity['comments']), expected)
                    self.assertEqual(data['article_trend']['counts'], activity['articles'])
                    self.assertEqual(data['comment_stats']['counts'], activity['comments'])
                    self.assertEqual(len(set(activity['dates'])), len(activity['dates']))
                    if days <= 30:
                        self.assertEqual(len(activity['dates']), days)
                        self.assertEqual(activity['dates'][-1], '01-02')
                        self.assertEqual(activity['articles'][-1], 1)
                    elif days == 90:
                        self.assertIn(len(activity['dates']), (13, 14))
                    if not extra:
                        self.assertEqual(data['user_comparison']['article_counts'], [expected])

    def test_user_chart_is_scoped_and_empty_periods_are_zero(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(reverse('analytics'), {'user_id': self.author.pk}).status_code, 403)
        data = self.client.get(reverse('analytics'), {'user_id': self.other.pk, 'time_range': '7d'}).data
        self.assertEqual(data['article_trend']['counts'], [0] * 7)
        self.assertEqual(data['stats']['view_count'], 0)
        self.assertFalse(data['category_distribution'])


class DashboardTests(APITestCase):
    """仪表盘统计功能测试套件"""
    
    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='dashboarduser',
            password='Testpass123!',
            email='dashboard@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='仪表盘测试分类')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='仪表盘测试文章',
            body='测试内容',
            author=cls.user,
            category=cls.category,
            status='published',
            view_count=100,
            like_count=10
        )
        # 创建测试评论
        cls.comment = Comment.objects.create(
            author=cls.user,
            article=cls.article,
            content='测试评论'
        )
    
    def setUp(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    
    def test_get_dashboard_statistics(self):
        """测试获取仪表盘统计数据"""
        url = reverse('dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回数据结构
        self.assertIn('statistics', response.data)
        self.assertIn('popular_articles', response.data)
        self.assertIn('recent_members', response.data)
        self.assertIn('latest_activities', response.data)
        
        # 验证统计数据字段
        stats = response.data['statistics']
        self.assertIn('article_count', stats)
        self.assertIn('comment_count', stats)
        self.assertIn('active_users', stats)
    
    def test_dashboard_requires_auth(self):
        """测试仪表盘需要认证"""
        self.client.credentials()  # 清除认证
        url = reverse('dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_popular_articles_order(self):
        """测试热门文章按浏览量排序"""
        # 创建多篇文章，不同浏览量
        Article.objects.create(
            title='低浏览量文章',
            body='内容',
            author=self.user,
            category=self.category,
            status='published',
            view_count=10
        )
        Article.objects.create(
            title='高浏览量文章',
            body='内容',
            author=self.user,
            category=self.category,
            status='published',
            view_count=500
        )
        
        url = reverse('dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        popular = response.data['popular_articles']
        if len(popular) >= 2:
            # 验证按浏览量降序排列
            for i in range(len(popular) - 1):
                self.assertGreaterEqual(
                    popular[i]['view_count'],
                    popular[i + 1]['view_count']
                )


class GlobalSearchPropertyTests(HypothesisTestCase):
    """全局搜索属性测试套件"""
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = CustomUser.objects.create_user(
            username='search_prop_user',
            password='Testpass123!',
            email='searchprop@example.com'
        )
        cls.category = Category.objects.create(title='搜索属性测试分类')
    
    @classmethod
    def tearDownClass(cls):
        Article.objects.filter(author=cls.user).delete()
        Document.objects.filter(author=cls.user).delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()
    
    def setUp(self):
        Article.objects.filter(author=self.user).delete()
        Document.objects.filter(author=self.user).delete()
    
    @given(
        keyword=st.text(min_size=2, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            whitelist_characters='_'
        )).filter(lambda x: x.strip() and len(x.strip()) >= 2)
    )
    @settings(max_examples=50, deadline=None)
    def test_search_coverage(self, keyword):
        """全局搜索覆盖

        搜索请求，结果应包含标题或内容匹配关键词的文章和文档
        """
        keyword = keyword.strip()
        
        # 创建包含关键词的文章
        article_with_keyword = Article.objects.create(
            title=f'文章标题包含 {keyword} 关键词',
            body='普通内容',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        # 创建内容包含关键词的文章
        article_body_keyword = Article.objects.create(
            title='普通标题',
            body=f'文章内容包含 {keyword} 关键词',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        # 创建不包含关键词的文章
        article_no_keyword = Article.objects.create(
            title='完全不相关的标题',
            body='完全不相关的内容',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        document_with_keyword = Document.objects.create(
            author=self.user, file='sample.pdf', description=f'文档描述包含 {keyword}'
        )

        # 执行搜索 - 使用 force_authenticate 进行认证
        from search.views import GlobalSearchView
        from rest_framework.test import APIRequestFactory, force_authenticate
        
        factory = APIRequestFactory()
        request = factory.get('/api/search/', {'q': keyword})
        force_authenticate(request, user=self.user)
        
        view = GlobalSearchView.as_view()
        response = view(request)
        
        # 验证搜索结果
        self.assertEqual(response.status_code, 200)
        
        # 验证包含关键词的文章被找到
        article_ids = [a['id'] for a in response.data['articles']]
        self.assertIn(article_with_keyword.id, article_ids,
            f"标题包含关键词 '{keyword}' 的文章应该被搜索到")
        self.assertIn(article_body_keyword.id, article_ids,
            f"内容包含关键词 '{keyword}' 的文章应该被搜索到")
        
        # 验证不包含关键词的文章不在结果中
        self.assertNotIn(article_no_keyword.id, article_ids,
            f"不包含关键词 '{keyword}' 的文章不应该被搜索到")
        
        # 验证包含关键词的文档被找到
        document_ids = [p['id'] for p in response.data['documents']]
        self.assertIn(document_with_keyword.id, document_ids,
            f"描述包含关键词 '{keyword}' 的文档应该被搜索到")
        
        # 清理
        article_with_keyword.delete()
        article_body_keyword.delete()
        article_no_keyword.delete()
        document_with_keyword.delete()


class DashboardStatisticsTests(HypothesisTestCase):
    """仪表盘统计属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证统计数据的准确性
    """
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = CustomUser.objects.create_user(
            username='stats_prop_user',
            password='Testpass123!',
            email='statsprop@example.com'
        )
        cls.category = Category.objects.create(title='统计属性测试分类')
    
    @classmethod
    def tearDownClass(cls):
        Article.objects.filter(author=cls.user).delete()
        Comment.objects.filter(author=cls.user).delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()
    
    def setUp(self):
        Article.objects.filter(author=self.user).delete()
        Comment.objects.filter(author=self.user).delete()
    
    @given(num_articles=st.integers(min_value=0, max_value=10))
    @settings(max_examples=50, deadline=None)
    def test_statistics_accuracy(self, num_articles):
        """统计数据准确性
        
        仪表盘统计请求，返回的文章总数应等于数据库中已发布文章的实际数量
        """
        # 清理现有数据
        Article.objects.filter(author=self.user).delete()
        
        # 创建指定数量的已发布文章
        for i in range(num_articles):
            Article.objects.create(
                title=f'统计测试文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
        
        # 创建一些草稿文章（不应计入统计）
        Article.objects.create(
            title='草稿文章',
            body='草稿内容',
            author=self.user,
            category=self.category,
            status='draft'
        )
        
        # 获取数据库中已发布文章的实际数量
        actual_published_count = Article.objects.filter(status='published').count()
        
        # 调用仪表盘 API - 使用 force_authenticate 进行认证
        from search.views import DashboardView
        from rest_framework.test import APIRequestFactory, force_authenticate
        
        factory = APIRequestFactory()
        request = factory.get('/api/search/dashboard/')
        force_authenticate(request, user=self.user)
        
        view = DashboardView.as_view()
        response = view(request)
        
        # 验证统计数据
        self.assertEqual(response.status_code, 200)
        
        # 验证文章总数等于数据库中已发布文章的实际数量
        reported_count = response.data['statistics']['article_count']
        self.assertEqual(reported_count, actual_published_count,
            f"报告的文章总数 {reported_count} 应等于实际已发布文章数 {actual_published_count}")
        
        # 清理
        Article.objects.filter(author=self.user).delete()
    
    @given(
        num_articles=st.integers(min_value=1, max_value=5),
        num_comments=st.integers(min_value=0, max_value=10)
    )
    @settings(max_examples=30, deadline=None)
    def test_comment_count_accuracy(self, num_articles, num_comments):
        """评论总数准确性
        
        仪表盘统计请求，返回的评论总数应等于数据库中评论的实际数量
        """
        # 清理现有数据
        Article.objects.filter(author=self.user).delete()
        Comment.objects.filter(author=self.user).delete()
        
        # 创建文章
        articles = []
        for i in range(num_articles):
            article = Article.objects.create(
                title=f'评论测试文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
            articles.append(article)
        
        # 创建评论
        for i in range(num_comments):
            article = articles[i % len(articles)]
            Comment.objects.create(
                author=self.user,
                article=article,
                content=f'测试评论_{i}'
            )
        
        # 获取数据库中评论的实际数量
        actual_comment_count = Comment.objects.count()
        
        # 调用仪表盘 API - 使用 force_authenticate 进行认证
        from search.views import DashboardView
        from rest_framework.test import APIRequestFactory, force_authenticate
        
        factory = APIRequestFactory()
        request = factory.get('/api/search/dashboard/')
        force_authenticate(request, user=self.user)
        
        view = DashboardView.as_view()
        response = view(request)
        
        # 验证统计数据
        self.assertEqual(response.status_code, 200)
        
        # 验证评论总数等于数据库中评论的实际数量
        reported_count = response.data['statistics']['comment_count']
        self.assertEqual(reported_count, actual_comment_count,
            f"报告的评论总数 {reported_count} 应等于实际评论数 {actual_comment_count}")
        
        # 清理
        Article.objects.filter(author=self.user).delete()
        Comment.objects.filter(author=self.user).delete()
