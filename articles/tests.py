from django.urls import reverse
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase  # type: ignore
from rest_framework import status  # type: ignore
from rest_framework_simplejwt.tokens import RefreshToken  # type: ignore
from hypothesis import given, strategies as st, settings
from hypothesis.extra.django import TestCase as HypothesisTestCase
from .models import Article, Category, Tag, ArticleLike, ArticleFavorite

CustomUser = get_user_model()


class ArticleTests(APITestCase):
    """文章功能测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试管理员用户
        cls.user = CustomUser.objects.create_superuser(
            username='testuser',
            password='Testpass123!',
            email='test@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='测试分类')
        # 创建测试标签
        cls.tag = Tag.objects.create(text='测试标签')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='测试文章',
            body='测试内容',
            author=cls.user,
            category=cls.category,
            status='published'
        )
        cls.article.tags.add(cls.tag)

    def setUp(self):
        # 获取JWT token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_create_article(self):
        """测试创建文章"""
        url = reverse('article-list')
        data = {
            'title': '新文章',
            'body': '新内容',
            'category_id': self.category.id,
            'tags': [self.tag.text],
            'status': 'published'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Article.objects.count(), 2)

    def test_full_summary_draft_and_lightweight_edit_detail(self):
        data = {'title': 'Draft', 'summary': '摘' * 200, 'body': 'body', 'status': 'draft'}
        response = self.client.post(reverse('article-list'), data, format='json')
        self.assertEqual(response.status_code, 201)
        pk = response.data['id']
        detail = reverse('article-detail', args=[pk])
        draft = self.client.get(detail + 'info/', {'include_comments': 'false'})
        self.assertEqual(draft.status_code, 200)
        self.assertNotIn('comments', draft.data)
        self.assertEqual(draft.data['summary'], data['summary'])
        self.assertEqual(Article.objects.get(pk=pk).view_count, 0)
        self.assertEqual(self.client.patch(detail, {'summary': '摘' * 201}).status_code, 400)
        self.assertEqual(self.client.patch(detail, {'status': 'published'}).status_code, 200)
        self.assertIn('comments', self.client.get(detail).data)
        self.assertEqual(Article.objects.filter(title='Draft').count(), 1)

    def test_get_article_list(self):
        """测试获取文章列表"""
        url = reverse('article-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_article_detail(self):
        """测试获取文章详情"""
        url = reverse('article-detail', args=[self.article.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], '测试文章')

    def test_update_article(self):
        """测试更新文章"""
        url = reverse('article-detail', args=[self.article.id])
        data = {
            'title': '更新后的标题',
            'body': '更新后的内容',
            'category_id': self.category.id,
            'tags': [self.tag.text]
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, '更新后的标题')

    def test_delete_article(self):
        """测试删除文章"""
        url = reverse('article-detail', args=[self.article.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Article.objects.count(), 0)

    def test_article_permissions(self):
        """测试文章权限"""
        # 创建另一个普通用户
        other_user = CustomUser.objects.create_user(
            username='otheruser',
            password='Testpass123!',
            email='other@example.com'
        )
        # 获取普通用户的JWT token
        refresh = RefreshToken.for_user(other_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        # 使用普通用户的token尝试修改文章
        url = reverse('article-detail', args=[self.article.id])
        data = {'title': '尝试修改'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        legacy = reverse('article-update-info', args=[self.article.pk])
        self.assertEqual(self.client.put(legacy, data, format='json').status_code, 403)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, '测试文章')

    def test_draft_visibility(self):
        author = CustomUser.objects.create_user(username='draft_author')
        draft = Article.objects.create(title='草稿', body='内容', author=author, category=self.category)
        detail = reverse('article-detail', args=[draft.pk])
        self.client.credentials()
        self.assertEqual(self.client.get(detail).status_code, 404)
        rows = self.client.get(reverse('article-list')).data['results']
        self.assertEqual([row['id'] for row in rows], [self.article.pk])
        self.assertFalse(rows[0]['is_liked'])
        category = self.client.get(reverse('category-detail', args=[self.category.pk]))
        self.assertEqual([row['title'] for row in category.data['articles']], ['测试文章'])
        self.client.force_authenticate(CustomUser.objects.create_user(username='reader'))
        self.assertEqual(self.client.get(detail).status_code, 404)
        self.client.force_authenticate(author)
        self.assertEqual(self.client.get(detail).status_code, 200)

    def test_tags_are_created_only_on_valid_submission(self):
        url = reverse('article-list')
        data = {'title': '', 'body': '内容', 'tags': ['新标签', '新标签']}
        self.assertEqual(self.client.post(url, data, format='json').status_code, 400)
        self.assertFalse(Tag.objects.filter(text='新标签').exists())
        data['title'] = '标题'
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['tags'], ['新标签'])

    def test_like_article(self):
        """测试点赞文章 API"""
        url = reverse('article-like', args=[self.article.id])
        
        # 第一次点赞
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['liked'])
        self.assertEqual(response.data['like_count'], 1)
        
        # 再次点赞（取消）
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['liked'])
        self.assertEqual(response.data['like_count'], 0)

    def test_favorite_article(self):
        """测试收藏文章 API"""
        url = reverse('article-favorite', args=[self.article.id])
        
        # 第一次收藏
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['favorited'])
        
        # 再次收藏（取消）
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['favorited'])

    def test_my_articles(self):
        """测试获取我的文章列表 API"""
        url = reverse('article-my')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 验证返回的文章都是当前用户的
        for article in response.data['results']:
            self.assertEqual(article['author']['username'], self.user.username)

    def test_my_articles_with_status_filter(self):
        """测试按状态筛选我的文章"""
        # 创建一篇草稿文章
        Article.objects.create(
            title='草稿文章',
            body='草稿内容',
            author=self.user,
            category=self.category,
            status='draft'
        )
        
        # 筛选已发布文章
        url = reverse('article-my') + '?status=published'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for article in response.data['results']:
            self.assertEqual(article['status'], 'published')
        
        # 筛选草稿文章
        url = reverse('article-my') + '?status=draft'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for article in response.data['results']:
            self.assertEqual(article['status'], 'draft')

    def test_removing_favorite_is_idempotent(self):
        endpoint = reverse('article-favorite', args=[self.article.id])
        self.assertTrue(self.client.post(endpoint).data['favorited'])
        for _ in range(2):
            self.assertFalse(self.client.delete(endpoint).data['favorited'])
        self.assertEqual(self.client.get(reverse('article-favorites')).data['count'], 0)

    def test_list_counts_and_user_flags_are_loaded_together(self):
        from comments.models import Comment
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self.client.post(reverse('article-favorite', args=[self.article.id]))
        self.client.post(reverse('article-like', args=[self.article.id]))
        for n in range(2):
            Comment.objects.create(author=self.user, article=self.article, content=f'Comment {n}')
        with CaptureQueriesContext(connection) as initial:
            item = self.client.get(reverse('article-list')).data['results'][0]
        self.assertEqual((item['comment_count'], item['favorite_count']), (2, 1))
        self.assertTrue(item['is_liked'] and item['is_favorited'])
        for n in range(6):
            Article.objects.create(author=self.user, title=f'Paper {n}', body='Test', status='published')
        with CaptureQueriesContext(connection) as larger:
            rows = self.client.get(reverse('article-list')).data['results']
        self.assertEqual(len(rows), 7)
        self.assertLessEqual(len(larger), len(initial))
        self.assertFalse(rows[0]['is_liked'] or rows[0]['is_favorited'])

    def test_favorites_list(self):
        """测试获取收藏列表 API"""
        # 先收藏文章
        ArticleFavorite.objects.create(user=self.user, article=self.article)
        
        url = reverse('article-favorites')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], self.article.id)

    def test_view_count_increment(self):
        """测试浏览量统计"""
        url = reverse('article-detail', args=[self.article.id])
        initial_view_count = self.article.view_count
        
        # 访问文章详情
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证浏览量增加
        self.article.refresh_from_db()
        self.assertEqual(self.article.view_count, initial_view_count + 1)
        
        # 再次访问
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证浏览量再次增加
        self.article.refresh_from_db()
        self.assertEqual(self.article.view_count, initial_view_count + 2)



class ArticleViewCountPropertyTests(HypothesisTestCase):
    """文章浏览量属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证浏览量统计功能的正确性
    """
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='viewcount_test_user',
            password='Testpass123!',
            email='viewcount@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='浏览量测试分类')
    
    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        Article.objects.filter(author=cls.user).delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()
    
    def setUp(self):
        # 每个测试前清理文章数据
        Article.objects.filter(author=self.user).delete()
    
    @given(num_views=st.integers(min_value=1, max_value=20))
    @settings(max_examples=100, deadline=None)
    def test_view_count_monotonic_increase(self, num_views):
        """浏览量单调递增
        
        文章详情页访问，文章的 view_count 应增加 1，且永不减少
        """
        # 创建测试文章
        article = Article.objects.create(
            title='浏览量测试文章',
            body='测试内容',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        initial_view_count = article.view_count
        
        # 模拟多次访问
        for i in range(num_views):
            previous_count = article.view_count
            article.increment_views()
            
            # 验证浏览量增加了 1
            self.assertEqual(article.view_count, previous_count + 1,
                f"第 {i+1} 次访问后，浏览量应为 {previous_count + 1}，实际为 {article.view_count}")
            
            # 验证浏览量永不减少（单调递增）
            self.assertGreaterEqual(article.view_count, previous_count,
                f"浏览量不应减少：之前 {previous_count}，现在 {article.view_count}")
        
        # 验证最终浏览量等于初始值加上访问次数
        self.assertEqual(article.view_count, initial_view_count + num_views,
            f"最终浏览量应为 {initial_view_count + num_views}，实际为 {article.view_count}")
        
        # 清理
        article.delete()
    
    @given(
        num_articles=st.integers(min_value=1, max_value=5),
        view_counts=st.lists(st.integers(min_value=0, max_value=10), min_size=1, max_size=5)
    )
    @settings(max_examples=50, deadline=None)
    def test_view_count_independence(self, num_articles, view_counts):
        """多文章浏览量独立性
        
        多篇文章，对一篇文章的浏览不应影响其他文章的浏览量
        """
        # 创建多篇文章
        articles = []
        for i in range(num_articles):
            article = Article.objects.create(
                title=f'浏览量测试文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
            articles.append(article)
        
        # 记录初始浏览量
        initial_counts = [a.view_count for a in articles]
        
        # 根据 view_counts 对文章进行浏览
        counts = view_counts[:num_articles]  # 截取到文章数量
        for i, num_views in enumerate(counts):
            for _ in range(num_views):
                articles[i].increment_views()
        
        # 验证每篇文章的浏览量正确增加
        for i, num_views in enumerate(counts):
            expected_count = initial_counts[i] + num_views
            self.assertEqual(articles[i].view_count, expected_count,
                f"文章 {i} 的浏览量应为 {expected_count}，实际为 {articles[i].view_count}")
        
        # 清理
        for article in articles:
            article.delete()


class ArticleLikeFavoritePropertyTests(HypothesisTestCase):
    """文章点赞和收藏属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证点赞和收藏功能的正确性
    """
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='proptest_user',
            password='Testpass123!',
            email='proptest@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='属性测试分类')
    
    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        ArticleLike.objects.all().delete()
        ArticleFavorite.objects.all().delete()
        Article.objects.filter(author=cls.user).delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()
    
    def setUp(self):
        # 每个测试前清理点赞和收藏数据
        ArticleLike.objects.all().delete()
        ArticleFavorite.objects.all().delete()
        Article.objects.filter(author=self.user).delete()
    
    @given(title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_like_idempotency(self, title):
        """点赞幂等性
        
        用户对同一文章的点赞操作，点赞后再次点赞应取消点赞，
        点赞数应在 0 和 1 之间切换
        """
        # 创建测试文章
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        # 初始状态：没有点赞
        self.assertEqual(ArticleLike.objects.filter(user=self.user, article=article).count(), 0)
        
        # 第一次点赞：应该创建点赞记录
        like, created = ArticleLike.objects.get_or_create(user=self.user, article=article)
        self.assertTrue(created)
        self.assertEqual(ArticleLike.objects.filter(user=self.user, article=article).count(), 1)
        
        # 再次点赞（取消）：应该删除点赞记录
        ArticleLike.objects.filter(user=self.user, article=article).delete()
        self.assertEqual(ArticleLike.objects.filter(user=self.user, article=article).count(), 0)
        
        # 再次点赞：应该重新创建点赞记录
        like, created = ArticleLike.objects.get_or_create(user=self.user, article=article)
        self.assertTrue(created)
        self.assertEqual(ArticleLike.objects.filter(user=self.user, article=article).count(), 1)
        
        # 验证 unique_together 约束：不能重复点赞
        try:
            with transaction.atomic():
                ArticleLike.objects.create(user=self.user, article=article)
            self.fail("应该抛出 IntegrityError")
        except IntegrityError:
            pass  # 预期行为
        
        # 清理
        article.delete()
    
    @given(title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_favorite_consistency(self, title):
        """收藏一致性
        
        用户收藏操作，收藏后该文章应出现在用户的收藏列表中，
        取消收藏后应从列表中移除
        """
        # 创建测试文章
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.user,
            category=self.category,
            status='published'
        )
        
        # 初始状态：没有收藏
        user_favorites = ArticleFavorite.objects.filter(user=self.user)
        self.assertNotIn(article.id, [f.article_id for f in user_favorites])
        
        # 收藏文章
        favorite, created = ArticleFavorite.objects.get_or_create(user=self.user, article=article)
        self.assertTrue(created)
        
        # 验证文章出现在收藏列表中
        user_favorites = ArticleFavorite.objects.filter(user=self.user)
        favorite_article_ids = [f.article_id for f in user_favorites]
        self.assertIn(article.id, favorite_article_ids)
        
        # 取消收藏
        ArticleFavorite.objects.filter(user=self.user, article=article).delete()
        
        # 验证文章从收藏列表中移除
        user_favorites = ArticleFavorite.objects.filter(user=self.user)
        favorite_article_ids = [f.article_id for f in user_favorites]
        self.assertNotIn(article.id, favorite_article_ids)
        
        # 验证 unique_together 约束：不能重复收藏
        ArticleFavorite.objects.create(user=self.user, article=article)
        try:
            with transaction.atomic():
                ArticleFavorite.objects.create(user=self.user, article=article)
            self.fail("应该抛出 IntegrityError")
        except IntegrityError:
            pass  # 预期行为
        
        # 清理
        article.delete()
    
    @given(
        num_articles=st.integers(min_value=1, max_value=5),
        like_pattern=st.lists(st.booleans(), min_size=1, max_size=5)
    )
    @settings(max_examples=50, deadline=None)
    def test_multiple_articles_like_independence(self, num_articles, like_pattern):
        """多文章点赞独立性
        
        多篇文章，对一篇文章的点赞操作不应影响其他文章的点赞状态
        """
        # 创建多篇文章
        articles = []
        for i in range(num_articles):
            article = Article.objects.create(
                title=f'测试文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
            articles.append(article)
        
        # 根据 like_pattern 对文章进行点赞
        pattern = like_pattern[:num_articles]  # 截取到文章数量
        for i, should_like in enumerate(pattern):
            if should_like:
                ArticleLike.objects.get_or_create(user=self.user, article=articles[i])
        
        # 验证点赞状态与 pattern 一致
        for i, should_like in enumerate(pattern):
            is_liked = ArticleLike.objects.filter(user=self.user, article=articles[i]).exists()
            self.assertEqual(is_liked, should_like, 
                f"文章 {i} 的点赞状态应为 {should_like}，实际为 {is_liked}")
        
        # 清理
        for article in articles:
            article.delete()
    
    @given(
        num_articles=st.integers(min_value=1, max_value=5),
        favorite_pattern=st.lists(st.booleans(), min_size=1, max_size=5)
    )
    @settings(max_examples=50, deadline=None)
    def test_multiple_articles_favorite_independence(self, num_articles, favorite_pattern):
        """多文章收藏独立性
        
        多篇文章，对一篇文章的收藏操作不应影响其他文章的收藏状态
        """
        # 创建多篇文章
        articles = []
        for i in range(num_articles):
            article = Article.objects.create(
                title=f'测试文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
            articles.append(article)
        
        # 根据 favorite_pattern 对文章进行收藏
        pattern = favorite_pattern[:num_articles]  # 截取到文章数量
        for i, should_favorite in enumerate(pattern):
            if should_favorite:
                ArticleFavorite.objects.get_or_create(user=self.user, article=articles[i])
        
        # 验证收藏状态与 pattern 一致
        for i, should_favorite in enumerate(pattern):
            is_favorited = ArticleFavorite.objects.filter(user=self.user, article=articles[i]).exists()
            self.assertEqual(is_favorited, should_favorite,
                f"文章 {i} 的收藏状态应为 {should_favorite}，实际为 {is_favorited}")
        
        # 清理
        for article in articles:
            article.delete()


class ArticlePaginationPropertyTests(HypothesisTestCase):
    """文章分页属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证分页功能的正确性
    """
    
    # 默认分页大小（与 settings.py 中的 PAGE_SIZE 一致）
    DEFAULT_PAGE_SIZE = 8
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_superuser(
            username='pagination_test_user',
            password='Testpass123!',
            email='pagination@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='分页测试分类')
    
    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        Article.objects.filter(author=cls.user).delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()
    
    def setUp(self):
        # 每个测试前清理所有文章数据，确保测试隔离
        Article.objects.all().delete()
        # 设置认证
        from rest_framework.test import APIClient
        self.api_client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    
    @given(num_articles=st.integers(min_value=0, max_value=30))
    @settings(max_examples=100, deadline=None)
    def test_pagination_consistency(self, num_articles):
        """文章列表分页一致性
        
        文章列表请求，返回的文章数量应不超过默认 pageSize (8)，
        且总数 count 应等于数据库中符合筛选条件的文章总数
        """
        # 清理确保测试隔离
        Article.objects.all().delete()
        
        # 创建指定数量的已发布文章
        for i in range(num_articles):
            Article.objects.create(
                title=f'分页测试文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
        
        # 请求文章列表，使用 author 筛选确保只获取当前测试创建的文章
        url = reverse('article-list')
        response = self.api_client.get(url, {
            'status': 'published',
            'author': self.user.id
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回的文章数量不超过默认 page_size
        results = response.data.get('results', [])
        self.assertLessEqual(len(results), self.DEFAULT_PAGE_SIZE,
            f"返回的文章数量 {len(results)} 超过了默认 page_size {self.DEFAULT_PAGE_SIZE}")
        
        # 验证 count 等于数据库中已发布文章的总数
        expected_count = Article.objects.filter(status='published', author=self.user).count()
        actual_count = response.data.get('count', 0)
        self.assertEqual(actual_count, expected_count,
            f"count 应为 {expected_count}，实际为 {actual_count}")
        
        # 验证返回的文章数量正确（应为 min(DEFAULT_PAGE_SIZE, num_articles)）
        expected_results_count = min(self.DEFAULT_PAGE_SIZE, num_articles)
        self.assertEqual(len(results), expected_results_count,
            f"返回的文章数量应为 {expected_results_count}，实际为 {len(results)}")
        
        # 清理
        Article.objects.filter(author=self.user).delete()


class ArticleFormValidationPropertyTests(HypothesisTestCase):
    """文章表单验证属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证表单验证功能的正确性
    """
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_superuser(
            username='validation_test_user',
            password='Testpass123!',
            email='validation@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='验证测试分类')
    
    @classmethod
    def tearDownClass(cls):
        Article.objects.filter(author=cls.user).delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()
    
    def setUp(self):
        # 每个测试前清理文章数据
        Article.objects.filter(author=self.user).delete()
        # 设置认证
        from rest_framework.test import APIClient
        self.api_client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    
    @given(
        title=st.text(alphabet=st.characters(blacklist_categories=['Cs', 'Cc']), min_size=1, max_size=100).filter(lambda x: x.strip()),
        body=st.text(alphabet=st.characters(blacklist_categories=['Cs', 'Cc']), min_size=1, max_size=500).filter(lambda x: x.strip())
    )
    @settings(max_examples=100, deadline=None)
    def test_valid_article_creation(self, title, body):
        """文章表单验证完整性 - 有效数据
        
        有效的 title 和 body，系统应成功创建文章
        """
        # 确保认证设置正确
        from rest_framework.test import APIClient
        client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 清理标题（去除首尾空格）
        clean_title = title.strip()[:100]
        
        url = reverse('article-list')
        data = {
            'title': clean_title,
            'body': body.strip(),
            'category_id': self.category.id,
            'status': 'draft'
        }
        
        response = client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED,
            f"创建文章失败: {response.data}")
        
        # 验证文章已创建
        self.assertTrue(Article.objects.filter(title=clean_title).exists())
        
        # 清理
        Article.objects.filter(title=clean_title).delete()
    
    @given(
        empty_title=st.sampled_from(['', '   ', '\t', '\n']),
        body=st.text(alphabet=st.characters(blacklist_categories=['Cs', 'Cc']), min_size=1, max_size=100).filter(lambda x: x.strip())
    )
    @settings(max_examples=50, deadline=None)
    def test_empty_title_rejection(self, empty_title, body):
        """文章表单验证完整性 - 空标题拒绝
        
        空的或仅包含空白字符的 title，系统应拒绝创建并返回验证错误
        """
        from rest_framework.test import APIClient
        client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('article-list')
        data = {
            'title': empty_title,
            'body': body.strip(),
            'category_id': self.category.id,
            'status': 'draft'
        }
        
        response = client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST,
            f"空标题应被拒绝，但返回了 {response.status_code}")
    
    @given(
        title=st.text(alphabet=st.characters(blacklist_categories=['Cs', 'Cc']), min_size=1, max_size=100).filter(lambda x: x.strip()),
        empty_body=st.sampled_from(['', '   ', '\t', '\n'])
    )
    @settings(max_examples=50, deadline=None)
    def test_empty_body_rejection(self, title, empty_body):
        """文章表单验证完整性 - 空正文拒绝
        
        空的或仅包含空白字符的 body，系统应拒绝创建并返回验证错误
        """
        from rest_framework.test import APIClient
        client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('article-list')
        data = {
            'title': title.strip(),
            'body': empty_body,
            'category_id': self.category.id,
            'status': 'draft'
        }
        
        response = client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST,
            f"空正文应被拒绝，但返回了 {response.status_code}")


class ArticlePermissionPropertyTests(HypothesisTestCase):
    """文章权限属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证权限控制功能的正确性
    """
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建文章作者
        cls.author = CustomUser.objects.create_user(
            username='permission_author',
            password='Testpass123!',
            email='author@example.com'
        )
        # 创建普通用户
        cls.other_user = CustomUser.objects.create_user(
            username='permission_other',
            password='Testpass123!',
            email='other@example.com'
        )
        # 创建管理员
        cls.admin = CustomUser.objects.create_superuser(
            username='permission_admin',
            password='Testpass123!',
            email='admin@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='权限测试分类')
    
    @classmethod
    def tearDownClass(cls):
        Article.objects.filter(author__in=[cls.author, cls.other_user, cls.admin]).delete()
        cls.category.delete()
        cls.author.delete()
        cls.other_user.delete()
        cls.admin.delete()
        super().tearDownClass()
    
    def setUp(self):
        # 每个测试前清理文章数据
        Article.objects.filter(author__in=[self.author, self.other_user, self.admin]).delete()
        # 设置 API 客户端
        from rest_framework.test import APIClient
        self.api_client = APIClient()
    
    @given(
        title=st.text(alphabet=st.characters(blacklist_categories=['Cs', 'Cc']), min_size=1, max_size=50).filter(lambda x: x.strip()),
        new_title=st.text(alphabet=st.characters(blacklist_categories=['Cs', 'Cc']), min_size=1, max_size=50).filter(lambda x: x.strip())
    )
    @settings(max_examples=50, deadline=None)
    def test_author_can_edit(self, title, new_title):
        """文章权限控制 - 作者可编辑
        
        作者能成功编辑自己的文章
        """
        # 创建文章
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.author,
            category=self.category,
            status='published'
        )
        
        # 使用作者身份
        refresh = RefreshToken.for_user(self.author)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 尝试编辑
        url = reverse('article-detail', args=[article.id])
        response = self.api_client.patch(url, {'title': new_title[:100]}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK,
            f"作者应能编辑自己的文章，但返回了 {response.status_code}")
        
        # 验证修改成功
        article.refresh_from_db()
        self.assertEqual(article.title, new_title[:100].strip())
        
        # 清理
        article.delete()
    
    @given(
        title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
        new_title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and '\x00' not in x)
    )
    @settings(max_examples=100, deadline=None)
    def test_non_author_cannot_edit(self, title, new_title):
        """文章权限控制 - 非作者不可编辑
        
        文章编辑请求，非作者非管理员用户应收到 403 错误
        """
        # 创建文章（作者是 author）
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.author,
            category=self.category,
            status='published'
        )
        
        # 使用其他用户身份
        refresh = RefreshToken.for_user(self.other_user)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 尝试编辑
        url = reverse('article-detail', args=[article.id])
        response = self.api_client.patch(url, {'title': new_title[:100]}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN,
            f"非作者应收到 403 错误，但返回了 {response.status_code}")
        
        # 验证文章未被修改
        article.refresh_from_db()
        self.assertEqual(article.title, title[:100])
        
        # 清理
        article.delete()
    
    @given(
        title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
        new_title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip() and '\x00' not in x)
    )
    @settings(max_examples=100, deadline=None)
    def test_admin_can_edit(self, title, new_title):
        """文章权限控制 - 管理员可编辑
        
        管理员应能编辑任何文章
        """
        # 创建文章（作者是普通用户）
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.author,
            category=self.category,
            status='published'
        )
        
        # 使用管理员身份
        refresh = RefreshToken.for_user(self.admin)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 尝试编辑
        url = reverse('article-detail', args=[article.id])
        response = self.api_client.patch(url, {'title': new_title[:100]}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK,
            f"管理员应能编辑任何文章，但返回了 {response.status_code}")
        
        # 验证修改成功
        article.refresh_from_db()
        self.assertEqual(article.title, new_title[:100].strip())
        
        # 清理
        article.delete()
    
    @given(title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_author_can_delete(self, title):
        """文章权限控制 - 作者可删除
        
        作者应能删除自己的文章
        """
        # 创建文章
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.author,
            category=self.category,
            status='published'
        )
        article_id = article.id
        
        # 使用作者身份
        refresh = RefreshToken.for_user(self.author)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 尝试删除
        url = reverse('article-detail', args=[article_id])
        response = self.api_client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT,
            f"作者应能删除自己的文章，但返回了 {response.status_code}")
        
        # 验证文章已删除
        self.assertFalse(Article.objects.filter(id=article_id).exists())
    
    @given(title=st.text(min_size=1, max_size=50).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_non_author_cannot_delete(self, title):
        """文章权限控制 - 非作者不可删除
        
        文章删除请求，非作者非管理员用户应收到 403 错误
        """
        # 创建文章（作者是 author）
        article = Article.objects.create(
            title=title[:100],
            body='测试内容',
            author=self.author,
            category=self.category,
            status='published'
        )
        article_id = article.id
        
        # 使用其他用户身份
        refresh = RefreshToken.for_user(self.other_user)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 尝试删除
        url = reverse('article-detail', args=[article_id])
        response = self.api_client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN,
            f"非作者应收到 403 错误，但返回了 {response.status_code}")
        
        # 验证文章未被删除
        self.assertTrue(Article.objects.filter(id=article_id).exists())
        
        # 清理
        article.delete()


class UserArticleFilterPropertyTests(HypothesisTestCase):
    """用户文章筛选属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证用户文章筛选功能的正确性
    """
    
    def setUp(self):
        """每个测试前创建用户和分类"""
        super().setUp()
        from rest_framework.test import APIClient
        
        # 清理之前的测试数据
        CustomUser.objects.filter(username__in=['filter_test_user', 'filter_other_user']).delete()
        Category.objects.filter(title='筛选测试分类').delete()
        
        # 创建测试用户
        self.user = CustomUser.objects.create_user(
            username='filter_test_user',
            password='Testpass123!',
            email='filter@example.com'
        )
        # 创建另一个用户
        self.other_user = CustomUser.objects.create_user(
            username='filter_other_user',
            password='Testpass123!',
            email='filter_other@example.com'
        )
        # 创建测试分类
        self.category = Category.objects.create(title='筛选测试分类')
        
        # 设置 API 客户端
        self.api_client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    
    @given(
        num_published=st.integers(min_value=0, max_value=5),
        num_draft=st.integers(min_value=0, max_value=5),
        num_other_user=st.integers(min_value=0, max_value=3)
    )
    @settings(max_examples=100, deadline=None)
    def test_my_articles_returns_only_current_user_articles(self, num_published, num_draft, num_other_user):
        """用户文章筛选
        
        用户文章列表请求，返回的所有文章的 author 应等于当前用户
        """
        # 清理确保测试隔离
        Article.objects.filter(author__in=[self.user, self.other_user]).delete()
        
        # 为当前用户创建已发布文章
        for i in range(num_published):
            Article.objects.create(
                title=f'用户已发布文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
        
        # 为当前用户创建草稿文章
        for i in range(num_draft):
            Article.objects.create(
                title=f'用户草稿文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='draft'
            )
        
        # 为其他用户创建文章
        for i in range(num_other_user):
            Article.objects.create(
                title=f'其他用户文章_{i}',
                body='测试内容',
                author=self.other_user,
                category=self.category,
                status='published'
            )
        
        # 请求我的文章列表
        url = reverse('article-my')
        response = self.api_client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回的所有文章都属于当前用户
        results = response.data.get('results', [])
        for article in results:
            self.assertEqual(article['author']['username'], self.user.username,
                f"返回的文章作者应为 {self.user.username}，实际为 {article['author']['username']}")
        
        # 验证返回的文章总数等于当前用户的文章数
        expected_count = num_published + num_draft
        actual_count = response.data.get('count', 0)
        self.assertEqual(actual_count, expected_count,
            f"返回的文章总数应为 {expected_count}，实际为 {actual_count}")
        
        # 清理
        Article.objects.filter(author__in=[self.user, self.other_user]).delete()
    
    @given(
        num_published=st.integers(min_value=1, max_value=5),
        num_draft=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=100, deadline=None)
    def test_my_articles_status_filter(self, num_published, num_draft):
        """用户文章筛选 - 状态筛选
        
        用户文章列表请求带有 status 参数，返回的所有文章的 status 应等于请求的值
        """
        # 清理确保测试隔离
        Article.objects.filter(author=self.user).delete()
        
        # 创建已发布文章
        for i in range(num_published):
            Article.objects.create(
                title=f'已发布文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='published'
            )
        
        # 创建草稿文章
        for i in range(num_draft):
            Article.objects.create(
                title=f'草稿文章_{i}',
                body='测试内容',
                author=self.user,
                category=self.category,
                status='draft'
            )
        
        # 筛选已发布文章
        url = reverse('article-my')
        response = self.api_client.get(url, {'status': 'published'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回的所有文章状态都是 published
        results = response.data.get('results', [])
        for article in results:
            self.assertEqual(article['status'], 'published',
                f"筛选 published 时，返回的文章状态应为 published，实际为 {article['status']}")
        
        # 验证返回的文章数量正确
        self.assertEqual(response.data.get('count', 0), num_published,
            f"已发布文章数量应为 {num_published}，实际为 {response.data.get('count', 0)}")
        
        # 筛选草稿文章
        response = self.api_client.get(url, {'status': 'draft'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回的所有文章状态都是 draft
        results = response.data.get('results', [])
        for article in results:
            self.assertEqual(article['status'], 'draft',
                f"筛选 draft 时，返回的文章状态应为 draft，实际为 {article['status']}")
        
        # 验证返回的文章数量正确
        self.assertEqual(response.data.get('count', 0), num_draft,
            f"草稿文章数量应为 {num_draft}，实际为 {response.data.get('count', 0)}")
        
        # 清理
        Article.objects.filter(author=self.user).delete()


class ArticleImageUploadTests(APITestCase):
    """文章图片上传测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='imageuser',
            password='Testpass123!',
            email='image@example.com'
        )

    def setUp(self):
        # 获取JWT token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_upload_image_success(self):
        """测试成功上传图片"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        import io
        
        # 创建一个测试图片
        image = Image.new('RGB', (100, 100), color='red')
        image_io = io.BytesIO()
        image.save(image_io, format='JPEG')
        image_io.seek(0)
        
        file = SimpleUploadedFile(
            'test_image.jpg',
            image_io.read(),
            content_type='image/jpeg'
        )
        
        url = reverse('article-upload-image')
        response = self.client.post(url, {'image': file}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('url', response.data)
        self.assertIn('filename', response.data)
        self.assertTrue(response.data['url'].endswith('.jpg'))

    def test_upload_image_without_auth(self):
        """测试未认证用户无法上传图片"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        # 移除认证
        self.client.credentials()
        
        file = SimpleUploadedFile('test.jpg', b'fake image content', content_type='image/jpeg')
        url = reverse('article-upload-image')
        response = self.client.post(url, {'image': file}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_upload_non_image_file(self):
        """测试上传非图片文件应失败"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        file = SimpleUploadedFile('test.txt', b'not an image', content_type='text/plain')
        url = reverse('article-upload-image')
        response = self.client.post(url, {'image': file}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('detail', response.data)

    def test_reject_invalid_image_content(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        for route, field in [('article-upload-image', 'image'), ('coverimage-list', 'file')]:
            file = SimpleUploadedFile('photo.jpg', b'not an image', content_type='image/jpeg')
            response = self.client.post(reverse(route), {field: file}, format='multipart')
            self.assertEqual(response.status_code, 400)

    def test_upload_large_image(self):
        """测试上传超大图片应失败"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        # 创建一个超过 5MB 的假文件
        large_content = b'x' * (6 * 1024 * 1024)  # 6MB
        file = SimpleUploadedFile('large.jpg', large_content, content_type='image/jpeg')
        
        url = reverse('article-upload-image')
        response = self.client.post(url, {'image': file}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('detail', response.data)

    def test_upload_image_without_file(self):
        """测试不提供文件应失败"""
        url = reverse('article-upload-image')
        response = self.client.post(url, {}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('detail', response.data)
