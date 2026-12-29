from django.contrib.auth import get_user_model
from django.urls import reverse
from django.db import IntegrityError, transaction
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from hypothesis import given, strategies as st, settings
from hypothesis.extra.django import TestCase as HypothesisTestCase

from articles.models import Article, Category
from .models import Comment, CommentLike

CustomUser = get_user_model()


class CommentTests(APITestCase):
    """评论功能测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='testuser',
            password='Testpass123!',
            email='test@example.com'
        )
        # 创建测试文章（将 content 改为 body）
        cls.article = Article.objects.create(
            title='测试文章',
            body='测试内容',
            status='published',
            author=cls.user
        )
        # 创建测试评论
        cls.comment = Comment.objects.create(
            content='测试评论',
            author=cls.user,
            article=cls.article
        )

    def setUp(self):
        # 使用 JWT 认证
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_comment_focus_resolves_nested_replies_and_stable_pages(self):
        child = Comment.objects.create(author=self.user, article=self.article, content='reply', parent=self.comment)
        reply = Comment.objects.create(author=self.user, article=self.article, content='nested', parent=child)
        Comment.objects.bulk_create([
            Comment(author=self.user, article=self.article, content=f'newer {n}', created=self.comment.created)
            for n in range(20)
        ])
        params = {'article_id': self.article.id, 'page_size': 20, 'focus': reply.id}
        url = reverse('comment-list')
        data = self.client.get(url, params).data
        self.assertEqual((data['page'], data['count']), (2, 21))
        self.assertEqual([c['id'] for c in data['results']], [self.comment.id])
        self.assertEqual(self.client.get(data['previous']).data['page'], 1)
        self.assertEqual(self.client.get(url, {**params, 'page': 1}).data['page'], 1)
        self.assertEqual(self.client.get(url, {**params, 'focus': 'invalid'}).status_code, 400)
        other = Article.objects.create(title='Other', author=self.user, body='Body', status='published')
        other_page = self.client.get(url, {**params, 'article_id': other.id}).data
        self.assertEqual((other_page['page'], other_page['results']), (1, []))

    def test_create_comment(self):
        """测试创建评论"""
        url = reverse('comment-list')
        data = {
            'content': '新评论',
            'article_id': self.article.id,  # 修改处：使用 article_id
            # 移除 'author' 字段，使用认证用户自动作为作者
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 2)

    def test_invalid_comment_links(self):
        other = Article.objects.create(title='另一篇', body='内容', author=self.user)
        for links in [{'article_id': other.pk, 'parent_id': self.comment.pk},
                      {'article_id': self.article.pk, 'parent_id': 999999},
                      {'article_id': 999999}]:
            response = self.client.post(reverse('comment-list'), {'content': '回复', **links}, format='json')
            self.assertEqual(response.status_code, 400)
        self.assertEqual(Comment.objects.count(), 1)
        detail = reverse('comment-detail', args=[self.comment.pk])
        self.assertEqual(self.client.patch(detail, {'article_id': other.pk}, format='json').status_code, 400)
        self.client.credentials()
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.article.status = 'draft'
        self.article.save()
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_image_only_and_invalid_images(self):
        import base64
        from io import BytesIO
        from PIL import Image

        buffer = BytesIO()
        Image.new('RGB', (8, 8)).save(buffer, format='PNG')
        image = 'data:image/png;base64,' + base64.b64encode(buffer.getvalue()).decode()
        url = reverse('comment-list')
        data = {'article_id': self.article.pk, 'content': ''}
        for images in ([], ['invalid'], [image, 'invalid'], [image] * 4):
            response = self.client.post(url, {**data, 'uploaded_images': images}, format='json')
            self.assertEqual(response.status_code, 400)
        self.assertEqual(Comment.objects.count(), 1)
        response = self.client.post(url, {**data, 'uploaded_images': [image]}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['has_image'])
        self.assertEqual(len(response.data['images']), 1)

    def test_get_comment_list(self):
        """测试获取评论列表"""
        url = reverse('comment-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_comment_detail(self):
        """测试获取评论详情"""
        url = reverse('comment-detail', args=[self.comment.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], '测试评论')

    def test_update_comment(self):
        """测试更新评论"""
        url = reverse('comment-detail', args=[self.comment.id])
        data = {'content': '更新后的评论'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.content, '更新后的评论')

    def test_delete_comment(self):
        """测试删除评论"""
        url = reverse('comment-detail', args=[self.comment.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Comment.objects.count(), 0)

    def test_comment_permissions(self):
        """测试评论权限"""
        # 创建另一个用户
        other_user = CustomUser.objects.create_user(
            username='otheruser',
            password='Testpass123!',
            email='other@example.com'
        )
        other_refresh = RefreshToken.for_user(other_user)

        # 切换为其他用户认证
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {other_refresh.access_token}')

        url = reverse('comment-detail', args=[self.comment.id])
        data = {'content': '尝试修改'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)



class CommentLikePropertyTests(HypothesisTestCase):
    """评论点赞属性测试套件

    使用 Hypothesis 进行属性基测试，验证评论点赞功能的正确性
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='comment_proptest_user',
            password='Testpass123!',
            email='comment_proptest@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='评论属性测试分类')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='评论属性测试文章',
            body='测试内容',
            author=cls.user,
            category=cls.category,
            status='published'
        )

    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        CommentLike.objects.all().delete()
        Comment.objects.filter(author=cls.user).delete()
        cls.article.delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        # 每个测试前清理点赞和评论数据
        CommentLike.objects.all().delete()
        Comment.objects.filter(author=self.user).delete()

    @given(content=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_comment_like_idempotency(self, content):
        """评论点赞幂等性

        用户对同一评论的点赞操作，点赞后再次点赞应取消点赞
        """
        # 创建测试评论
        comment = Comment.objects.create(
            content=content[:200],
            author=self.user,
            article=self.article
        )

        # 初始状态：没有点赞
        self.assertEqual(CommentLike.objects.filter(user=self.user, comment=comment).count(), 0)
        self.assertEqual(comment.like_count, 0)

        # 第一次点赞：应该创建点赞记录
        like, created = CommentLike.objects.get_or_create(user=self.user, comment=comment)
        self.assertTrue(created)
        self.assertEqual(CommentLike.objects.filter(user=self.user, comment=comment).count(), 1)

        # 再次点赞（取消）：应该删除点赞记录
        CommentLike.objects.filter(user=self.user, comment=comment).delete()
        self.assertEqual(CommentLike.objects.filter(user=self.user, comment=comment).count(), 0)

        # 再次点赞：应该重新创建点赞记录
        like, created = CommentLike.objects.get_or_create(user=self.user, comment=comment)
        self.assertTrue(created)
        self.assertEqual(CommentLike.objects.filter(user=self.user, comment=comment).count(), 1)

        # 验证 unique_together 约束：不能重复点赞
        try:
            with transaction.atomic():
                CommentLike.objects.create(user=self.user, comment=comment)
            self.fail("应该抛出 IntegrityError")
        except IntegrityError:
            pass  # 预期行为

        # 清理
        comment.delete()

    @given(
        num_comments=st.integers(min_value=1, max_value=5),
        like_pattern=st.lists(st.booleans(), min_size=1, max_size=5)
    )
    @settings(max_examples=50, deadline=None)
    def test_multiple_comments_like_independence(self, num_comments, like_pattern):
        """多评论点赞独立性

        多条评论，对一条评论的点赞操作不应影响其他评论的点赞状态
        """
        # 创建多条评论
        comments = []
        for i in range(num_comments):
            comment = Comment.objects.create(
                content=f'测试评论_{i}',
                author=self.user,
                article=self.article
            )
            comments.append(comment)

        # 根据 like_pattern 对评论进行点赞
        pattern = like_pattern[:num_comments]  # 截取到评论数量
        for i, should_like in enumerate(pattern):
            if should_like:
                CommentLike.objects.get_or_create(user=self.user, comment=comments[i])

        # 验证点赞状态与 pattern 一致
        for i, should_like in enumerate(pattern):
            is_liked = CommentLike.objects.filter(user=self.user, comment=comments[i]).exists()
            self.assertEqual(is_liked, should_like,
                f"评论 {i} 的点赞状态应为 {should_like}，实际为 {is_liked}")

        # 清理
        for comment in comments:
            comment.delete()

    @given(
        num_users=st.integers(min_value=1, max_value=3),
        like_pattern=st.lists(st.booleans(), min_size=1, max_size=3)
    )
    @settings(max_examples=30, deadline=None)
    def test_multiple_users_like_same_comment(self, num_users, like_pattern):
        """多用户点赞同一评论

        多个用户对同一评论的点赞，各用户的点赞状态应独立
        """
        # 创建测试评论
        comment = Comment.objects.create(
            content='多用户点赞测试评论',
            author=self.user,
            article=self.article
        )

        # 创建多个用户
        users = [self.user]
        for i in range(num_users - 1):
            user = CustomUser.objects.create_user(
                username=f'multiuser_{i}_{comment.id}',
                password='Testpass123!',
                email=f'multiuser_{i}_{comment.id}@example.com'
            )
            users.append(user)

        # 根据 like_pattern 让用户点赞
        pattern = like_pattern[:len(users)]
        for i, should_like in enumerate(pattern):
            if should_like:
                CommentLike.objects.get_or_create(user=users[i], comment=comment)

        # 验证每个用户的点赞状态
        for i, should_like in enumerate(pattern):
            is_liked = CommentLike.objects.filter(user=users[i], comment=comment).exists()
            self.assertEqual(is_liked, should_like,
                f"用户 {i} 的点赞状态应为 {should_like}，实际为 {is_liked}")

        # 验证总点赞数
        expected_like_count = sum(1 for like in pattern if like)
        actual_like_count = CommentLike.objects.filter(comment=comment).count()
        self.assertEqual(actual_like_count, expected_like_count)

        # 清理
        for user in users[1:]:  # 跳过 self.user
            user.delete()
        comment.delete()


class CommentCreationPropertyTests(HypothesisTestCase):
    """评论创建属性测试套件

    使用 Hypothesis 进行属性基测试，验证评论创建功能的正确性
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='comment_creation_user',
            password='Testpass123!',
            email='comment_creation@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='评论创建测试分类')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='评论创建测试文章',
            body='测试内容',
            author=cls.user,
            category=cls.category,
            status='published'
        )

    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        Comment.objects.filter(author=cls.user).delete()
        cls.article.delete()
        cls.category.delete()
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        # 每个测试前清理评论数据
        Comment.objects.filter(author=self.user).delete()

    @given(content=st.text(min_size=1, max_size=500).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_comment_creation_completeness(self, content):
        """评论创建完整性

        评论创建请求，成功后评论应出现在对应文章的评论列表中，
        且包含正确的作者和内容
        """
        # 创建评论
        comment = Comment.objects.create(
            content=content.strip()[:1000],  # 限制长度
            author=self.user,
            article=self.article
        )

        # 验证评论已创建
        self.assertIsNotNone(comment.id)

        # 验证评论出现在文章的评论列表中
        article_comments = Comment.objects.filter(article=self.article)
        self.assertIn(comment, article_comments)

        # 验证作者正确
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.author.id, self.user.id)

        # 验证内容正确
        self.assertEqual(comment.content, content.strip()[:1000])

        # 验证文章关联正确
        self.assertEqual(comment.article, self.article)
        self.assertEqual(comment.article.id, self.article.id)

        # 清理
        comment.delete()

    @given(
        num_comments=st.integers(min_value=1, max_value=10),
        contents=st.lists(
            st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
            min_size=1,
            max_size=10
        )
    )
    @settings(max_examples=50, deadline=None)
    def test_multiple_comments_creation(self, num_comments, contents):
        """多评论创建完整性

        多条评论创建，所有评论都应出现在文章评论列表中
        """
        # 使用实际数量
        actual_count = min(num_comments, len(contents))
        if actual_count == 0:
            return

        created_comments = []
        for i in range(actual_count):
            content = contents[i].strip()[:500]
            if not content:
                continue
            comment = Comment.objects.create(
                content=content,
                author=self.user,
                article=self.article
            )
            created_comments.append(comment)

        # 验证所有评论都在文章评论列表中
        article_comments = Comment.objects.filter(article=self.article)
        for comment in created_comments:
            self.assertIn(comment, article_comments)

        # 验证评论数量
        self.assertEqual(
            article_comments.filter(id__in=[c.id for c in created_comments]).count(),
            len(created_comments)
        )

        # 清理
        for comment in created_comments:
            comment.delete()


class CommentReplyPropertyTests(HypothesisTestCase):
    """评论回复属性测试套件

    使用 Hypothesis 进行属性基测试，验证评论回复功能的正确性
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='comment_reply_user',
            password='Testpass123!',
            email='comment_reply@example.com'
        )
        cls.other_user = CustomUser.objects.create_user(
            username='comment_reply_other',
            password='Testpass123!',
            email='comment_reply_other@example.com'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='评论回复测试分类')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='评论回复测试文章',
            body='测试内容',
            author=cls.user,
            category=cls.category,
            status='published'
        )

    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        Comment.objects.filter(article=cls.article).delete()
        cls.article.delete()
        cls.category.delete()
        cls.other_user.delete()
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        # 每个测试前清理评论数据
        Comment.objects.filter(article=self.article).delete()

    @given(
        parent_content=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
        reply_content=st.text(min_size=1, max_size=200).filter(lambda x: x.strip())
    )
    @settings(max_examples=100, deadline=None)
    def test_comment_reply_association(self, parent_content, reply_content):
        """评论回复关联

        回复评论，新评论的 parent 字段应正确引用被回复的评论 ID
        """
        # 创建父评论
        parent_comment = Comment.objects.create(
            content=parent_content.strip()[:500],
            author=self.user,
            article=self.article
        )

        # 创建回复评论
        reply_comment = Comment.objects.create(
            content=reply_content.strip()[:500],
            author=self.other_user,
            article=self.article,
            parent=parent_comment
        )

        # 验证回复的 parent 字段正确引用父评论
        self.assertEqual(reply_comment.parent, parent_comment)
        self.assertEqual(reply_comment.parent.id, parent_comment.id)

        # 验证父评论的 children 包含回复
        self.assertIn(reply_comment, parent_comment.children.all())

        # 验证回复和父评论属于同一文章
        self.assertEqual(reply_comment.article, parent_comment.article)

        # 清理
        reply_comment.delete()
        parent_comment.delete()

    @given(
        num_replies=st.integers(min_value=1, max_value=5),
        reply_contents=st.lists(
            st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
            min_size=1,
            max_size=5
        )
    )
    @settings(max_examples=50, deadline=None)
    def test_multiple_replies_to_same_comment(self, num_replies, reply_contents):
        """多回复关联

        对同一评论的多条回复，所有回复的 parent 都应指向同一父评论
        """
        # 创建父评论
        parent_comment = Comment.objects.create(
            content='父评论内容',
            author=self.user,
            article=self.article
        )

        # 创建多条回复
        actual_count = min(num_replies, len(reply_contents))
        replies = []
        for i in range(actual_count):
            content = reply_contents[i].strip()[:500]
            if not content:
                continue
            reply = Comment.objects.create(
                content=content,
                author=self.other_user,
                article=self.article,
                parent=parent_comment
            )
            replies.append(reply)

        # 验证所有回复的 parent 都指向同一父评论
        for reply in replies:
            self.assertEqual(reply.parent, parent_comment)
            self.assertEqual(reply.parent.id, parent_comment.id)

        # 验证父评论的 children 数量正确
        self.assertEqual(parent_comment.children.count(), len(replies))

        # 清理
        for reply in replies:
            reply.delete()
        parent_comment.delete()

    @given(
        depth=st.integers(min_value=2, max_value=4),
        contents=st.lists(
            st.text(min_size=1, max_size=50).filter(lambda x: x.strip()),
            min_size=2,
            max_size=4
        )
    )
    @settings(max_examples=30, deadline=None)
    def test_nested_reply_chain(self, depth, contents):
        """嵌套回复链

        嵌套回复链，每个回复的 parent 应正确指向其直接父评论
        """
        actual_depth = min(depth, len(contents))
        if actual_depth < 2:
            return

        comments = []
        # 创建第一条评论（无父评论）
        first_comment = Comment.objects.create(
            content=contents[0].strip()[:500] or '第一条评论',
            author=self.user,
            article=self.article
        )
        comments.append(first_comment)

        # 创建嵌套回复链
        for i in range(1, actual_depth):
            content = contents[i].strip()[:500] or f'回复_{i}'
            reply = Comment.objects.create(
                content=content,
                author=self.other_user if i % 2 else self.user,
                article=self.article,
                parent=comments[-1]  # 回复上一条评论
            )
            comments.append(reply)

        # 验证回复链的 parent 关联正确
        for i in range(1, len(comments)):
            self.assertEqual(comments[i].parent, comments[i-1])
            self.assertEqual(comments[i].parent.id, comments[i-1].id)

        # 验证第一条评论没有 parent
        self.assertIsNone(comments[0].parent)

        # 清理（从后往前删除）
        for comment in reversed(comments):
            comment.delete()


class CommentPermissionPropertyTests(APITestCase, HypothesisTestCase):
    """评论权限属性测试套件

    使用 Hypothesis 进行属性基测试，验证评论权限控制的正确性
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 禁用测试期间的 403 警告日志
        import logging
        logging.getLogger('django.request').setLevel(logging.ERROR)
        # 创建测试用户
        cls.author = CustomUser.objects.create_user(
            username='comment_perm_author',
            password='Testpass123!',
            email='comment_perm_author@example.com'
        )
        cls.other_user = CustomUser.objects.create_user(
            username='comment_perm_other',
            password='Testpass123!',
            email='comment_perm_other@example.com'
        )
        cls.admin_user = CustomUser.objects.create_user(
            username='comment_perm_admin',
            password='Testpass123!',
            email='comment_perm_admin@example.com',
            role='admin'
        )
        # 创建测试分类
        cls.category = Category.objects.create(title='评论权限测试分类')
        # 创建测试文章
        cls.article = Article.objects.create(
            title='评论权限测试文章',
            body='测试内容',
            author=cls.author,
            category=cls.category,
            status='published'
        )

    @classmethod
    def tearDownClass(cls):
        # 清理测试数据
        Comment.objects.filter(article=cls.article).delete()
        cls.article.delete()
        cls.category.delete()
        cls.admin_user.delete()
        cls.other_user.delete()
        cls.author.delete()
        super().tearDownClass()

    def setUp(self):
        # 每个测试前清理评论数据
        Comment.objects.filter(article=self.article).delete()

    @given(content=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()))
    @settings(max_examples=50, deadline=None)
    def test_author_can_delete_own_comment(self, content):
        """评论权限控制 - 作者可删除

        评论删除请求，评论作者应能成功删除自己的评论
        """
        # 创建评论
        comment = Comment.objects.create(
            content=content.strip()[:500],
            author=self.author,
            article=self.article
        )
        comment_id = comment.id

        # 使用作者身份认证
        refresh = RefreshToken.for_user(self.author)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        # 删除评论
        url = reverse('comment-detail', args=[comment_id])
        response = self.client.delete(url)

        # 验证删除成功
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=comment_id).exists())

    @given(content=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()))
    @settings(max_examples=50, deadline=None)
    def test_other_user_cannot_delete_comment(self, content):
        """评论权限控制 - 非作者不可删除

        评论删除请求，非作者非管理员用户应收到 403 错误
        """
        # 创建评论（作者是 self.author）
        comment = Comment.objects.create(
            content=content.strip()[:500],
            author=self.author,
            article=self.article
        )
        comment_id = comment.id

        # 使用其他用户身份认证
        refresh = RefreshToken.for_user(self.other_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        # 尝试删除评论
        url = reverse('comment-detail', args=[comment_id])
        response = self.client.delete(url)

        # 验证返回 403 错误
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # 验证评论仍然存在
        self.assertTrue(Comment.objects.filter(id=comment_id).exists())

        # 清理
        comment.delete()

    @given(content=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()))
    @settings(max_examples=50, deadline=None)
    def test_admin_can_delete_any_comment(self, content):
        """评论权限控制 - 管理员可删除任意评论

        评论删除请求，管理员应能删除任意用户的评论
        """
        # 创建评论（作者是普通用户）
        comment = Comment.objects.create(
            content=content.strip()[:500],
            author=self.author,
            article=self.article
        )
        comment_id = comment.id

        # 使用管理员身份认证
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        # 删除评论
        url = reverse('comment-detail', args=[comment_id])
        response = self.client.delete(url)

        # 验证删除成功
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=comment_id).exists())

    @given(
        num_comments=st.integers(min_value=1, max_value=3),
        contents=st.lists(
            st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
            min_size=1,
            max_size=3
        )
    )
    @settings(max_examples=30, deadline=None)
    def test_permission_consistency_across_comments(self, num_comments, contents):
        """权限一致性

        多条评论，权限控制应对所有评论一致生效
        """
        actual_count = min(num_comments, len(contents))
        if actual_count == 0:
            return

        # 创建多条评论
        comments = []
        for i in range(actual_count):
            content = contents[i].strip()[:500]
            if not content:
                continue
            comment = Comment.objects.create(
                content=content,
                author=self.author,
                article=self.article
            )
            comments.append(comment)

        if not comments:
            return

        # 使用其他用户身份认证
        refresh = RefreshToken.for_user(self.other_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        # 验证其他用户不能删除任何评论
        for comment in comments:
            url = reverse('comment-detail', args=[comment.id])
            response = self.client.delete(url)
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # 验证所有评论仍然存在
        for comment in comments:
            self.assertTrue(Comment.objects.filter(id=comment.id).exists())

        # 清理
        for comment in comments:
            comment.delete()
