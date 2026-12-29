from unittest.mock import patch

from django.db import transaction
from django.test import TestCase
from .utils import create_and_push_notification, bulk_create_and_push_notifications
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Announcement, Notification
from rest_framework_simplejwt.tokens import RefreshToken
from hypothesis import given, strategies as st, settings as hypothesis_settings
from hypothesis.extra.django import TestCase as HypothesisTestCase
from articles.models import Article, Category
from comments.models import Comment

CustomUser = get_user_model()


class NotificationTests(APITestCase):
    """通知功能测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='testuser',
            password='Testpass123!',
            email='test@example.com'
        )
        # 创建测试通知
        cls.notification = Notification.objects.create(
            user=cls.user,
            content='这是一条测试通知',
            notification_type='announcement'
        )

    def setUp(self):
        # 获取JWT token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    @patch('notifications.utils.send_notification_to_websocket')
    def test_push_once_after_commit(self, push):
        data = dict(user=self.user, content='hello', notification_type='system')
        with self.captureOnCommitCallbacks(execute=True):
            single = create_and_push_notification(**data)
            batch = bulk_create_and_push_notifications([data, data])
            direct = Notification.objects.create(**data)
            direct.mark_as_read()
            with transaction.atomic():
                create_and_push_notification(**data)
                transaction.set_rollback(True)
            push.assert_not_called()
        self.assertEqual([call.args[0].pk for call in push.call_args_list],
                         [single.pk, batch[0].pk, batch[1].pk, direct.pk])

    def test_notification_writes_are_limited_to_dedicated_actions(self):
        other = CustomUser.objects.create_user(username='other')
        data = dict(user=other.pk, content='hello', notification_type='announcement')
        detail = reverse('notification-detail', args=[self.notification.pk])
        self.assertEqual(self.client.post(reverse('notification-list'), data).status_code, 405)
        self.assertEqual(self.client.patch(detail, data).status_code, 405)
        self.assertEqual(self.client.put(detail, data).status_code, 405)
        self.assertEqual(self.client.post(reverse('notification-create-announcement'), data).status_code, 403)
        self.assertFalse(other.notifications.exists())
        self.assertEqual(self.client.delete(detail).status_code, 204)

    def test_announcement_targets(self):
        admin = CustomUser.objects.create_user(username='admin', is_staff=True)
        self.client.force_authenticate(admin)
        url = reverse('notification-create-announcement')
        for data in ({'target': 'unknown'}, {'target': 'selected'},
                     {'target': 'selected', 'user_ids': ['invalid']},
                     {'target': 'selected', 'user_ids': [self.user.pk, 999999]},
                     {'target': 'all', 'content': '   '}):
            with self.subTest(data=data):
                response = self.client.post(url, {'content': 'hello', **data}, format='json')
                self.assertEqual(response.status_code, 400)
        self.assertEqual(Notification.objects.count(), 1)
        response = self.client.post(url, dict(content='hello', target='selected',
                                              user_ids=[self.user.pk]), format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['count'], 1)
        self.assertFalse(admin.notifications.exists())

    def test_page_size_and_stable_order(self):
        Notification.objects.bulk_create([
            Notification(user=self.user, content=str(i), notification_type='system',
                         created_at=self.notification.created_at) for i in range(20)
        ])
        url = reverse('notification-list')
        first = self.client.get(url, {'page_size': 20}).data
        second = self.client.get(url, {'page_size': 20, 'page': 2}).data
        self.assertEqual(len(first['results']), 20)
        self.assertEqual([row['id'] for row in second['results']], [self.notification.pk])
        self.assertEqual(len(self.client.get(url).data['results']), 8)

    @patch('notifications.utils.send_notification_to_websocket')
    def test_announcement_mentions_do_not_duplicate(self, push):
        announcement = Announcement.objects.create(title='组会', content='@all @testuser @testuser')
        with self.captureOnCommitCallbacks(execute=True):
            announcement.send_announcement_with_mentions()
        push.assert_called_once()
        self.assertEqual(push.call_args.args[0].user_id, self.user.pk)

    def test_mentions_preserve_username_and_ignore_email_addresses(self):
        targets = [CustomUser.objects.create_user(username=name)
                   for name in ('first.last', 'lab-01', 'group+test', '枚举用户', 'guest@lab.edu')]
        CustomUser.objects.create_user(username='first')
        CustomUser.objects.create_user(username='lab')
        content = ('联系 team@all.example，@first.last @first.last，@lab-01 '
                   '@group+test @枚举用户 @guest@lab.edu。')
        article = Article.objects.create(author=self.user, title='讨论', body='正文', status='published')
        comment = Comment.objects.create(article=article, author=self.user, content=content)
        self.assertCountEqual(Notification.objects.filter(related_comment=comment).values_list('user_id', flat=True),
                              [user.pk for user in targets])
        announcement = Announcement.objects.create(title='联络', content=content)
        announcement.send_announcement_with_mentions()
        recipients = Notification.objects.filter(related_comment__isnull=True).exclude(pk=self.notification.pk)
        self.assertCountEqual(recipients.values_list('user_id', flat=True), [user.pk for user in targets])

    def test_all_mention_respects_draft_visibility_and_no_duplicate_recipient(self):
        member = CustomUser.objects.create_user(username='member')
        CustomUser.objects.create_user(username='former', is_active=False)
        article = Article.objects.create(author=self.user, title='备忘', body='正文', status='draft')
        draft = Comment.objects.create(article=article, author=self.user, content='@all @member')
        self.assertFalse(Notification.objects.filter(related_comment=draft).exists())
        article.status = 'published'
        article.save()
        public = Comment.objects.create(article=article, author=self.user, content='@member @all @all')
        self.assertEqual(list(Notification.objects.filter(related_comment=public).values_list('user_id', flat=True)),
                         [member.pk])

    def test_get_notification_list(self):
        """测试获取通知列表"""
        url = reverse('notification-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_notification_detail(self):
        """测试获取通知详情"""
        url = reverse('notification-detail', args=[self.notification.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], '这是一条测试通知')

    def test_mark_notification_as_read(self):
        """测试标记通知为已读"""
        url = reverse('notification-mark-read', args=[self.notification.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_mark_all_notifications_as_read(self):
        """测试标记所有通知为已读"""
        url = reverse('notification-mark-all-read')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_notification_permissions(self):
        """测试通知权限"""
        # 创建另一个用户
        other_user = CustomUser.objects.create_user(
            username='otheruser',
            password='Testpass123!',
            email='other@example.com'
        )
        other_refresh = RefreshToken.for_user(other_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {other_refresh.access_token}')

        # 使用其他用户的token尝试访问通知
        url = reverse('notification-detail', args=[self.notification.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class CommentNotificationTests(HypothesisTestCase):
    """评论通知属性测试套件"""

    def setUp(self):
        """每个测试前创建基础数据"""
        import uuid
        unique_id = uuid.uuid4().hex[:8]
        
        # 创建文章作者
        self.article_author = CustomUser.objects.create_user(
            username=f'article_author_{unique_id}',
            password='Testpass123!',
            email=f'author_{unique_id}@example.com'
        )
        # 创建评论者
        self.commenter = CustomUser.objects.create_user(
            username=f'commenter_{unique_id}',
            password='Testpass123!',
            email=f'commenter_{unique_id}@example.com'
        )
        # 创建回复者
        self.replier = CustomUser.objects.create_user(
            username=f'replier_{unique_id}',
            password='Testpass123!',
            email=f'replier_{unique_id}@example.com'
        )
        # 创建分类
        self.category = Category.objects.create(
            title=f'测试分类_{unique_id}'
        )
        # 创建文章
        self.article = Article.objects.create(
            title=f'测试文章_{unique_id}',
            body='测试内容',
            author=self.article_author,
            category=self.category,
            status='published'
        )

    def tearDown(self):
        """每个测试后清理数据"""
        Comment.objects.all().delete()
        Notification.objects.all().delete()
        Article.objects.all().delete()
        Category.objects.all().delete()
        CustomUser.objects.all().delete()

    @given(content=st.text(min_size=1, max_size=200).filter(lambda x: x.strip() and '@' not in x))
    @hypothesis_settings(max_examples=100, deadline=None)
    def test_comment_notification_trigger(self, content):
        """评论通知触发
        
        新评论创建，文章作者应收到一条类型为 'comment' 的通知
        """
        # 清除之前的通知
        Notification.objects.all().delete()
        
        # 创建评论
        comment = Comment.objects.create(
            author=self.commenter,
            article=self.article,
            content=content
        )
        
        # 验证文章作者收到通知
        notifications = Notification.objects.filter(
            user=self.article_author,
            notification_type='comment'
        )
        
        # 断言：文章作者应收到一条评论通知
        self.assertEqual(notifications.count(), 1)
        notification = notifications.first()
        self.assertIn(self.commenter.username, notification.content)
        self.assertIn(self.article.title, notification.content)

    @given(
        parent_content=st.text(min_size=1, max_size=100).filter(lambda x: x.strip() and '@' not in x),
        reply_content=st.text(min_size=1, max_size=100).filter(lambda x: x.strip() and '@' not in x)
    )
    @hypothesis_settings(max_examples=100, deadline=None)
    def test_reply_notification_trigger(self, parent_content, reply_content):
        """回复通知触发
        
        评论回复，被回复评论的作者应收到一条通知
        """
        # 清除之前的通知
        Notification.objects.all().delete()
        
        # 创建父评论
        parent_comment = Comment.objects.create(
            author=self.commenter,
            article=self.article,
            content=parent_content
        )
        
        # 清除父评论创建时产生的通知
        Notification.objects.all().delete()
        
        # 创建回复评论
        reply_comment = Comment.objects.create(
            author=self.replier,
            article=self.article,
            content=reply_content,
            parent=parent_comment
        )
        
        # 验证被回复者收到通知
        notifications = Notification.objects.filter(
            user=self.commenter,
            notification_type='reply'
        )
        
        # 断言：被回复者应收到一条通知
        self.assertEqual(notifications.count(), 1)
        notification = notifications.first()
        self.assertIn(self.replier.username, notification.content)

    def test_no_self_notification_on_comment(self):
        """测试作者评论自己的文章不会收到通知"""
        # 清除之前的通知
        Notification.objects.all().delete()
        
        # 文章作者评论自己的文章
        comment = Comment.objects.create(
            author=self.article_author,
            article=self.article,
            content='作者自己的评论'
        )
        
        # 验证文章作者没有收到通知
        notifications = Notification.objects.filter(
            user=self.article_author,
            notification_type='comment'
        )
        
        self.assertEqual(notifications.count(), 0)

    def test_no_self_notification_on_reply(self):
        """测试用户回复自己的评论不会收到通知"""
        # 清除之前的通知
        Notification.objects.all().delete()
        
        # 创建父评论
        parent_comment = Comment.objects.create(
            author=self.commenter,
            article=self.article,
            content='父评论'
        )
        
        # 清除父评论创建时产生的通知
        Notification.objects.all().delete()
        
        # 用户回复自己的评论
        reply_comment = Comment.objects.create(
            author=self.commenter,
            article=self.article,
            content='自己回复自己',
            parent=parent_comment
        )
        
        # 验证评论者没有收到自己回复自己的通知
        notifications = Notification.objects.filter(
            user=self.commenter,
            notification_type='reply'
        )
        
        self.assertEqual(notifications.count(), 0)

    def test_both_article_author_and_parent_author_notified(self):
        """测试回复评论时，文章作者和被回复者都收到通知"""
        # 清除之前的通知
        Notification.objects.all().delete()

        # 创建父评论（由 commenter 发表）
        parent_comment = Comment.objects.create(
            author=self.commenter,
            article=self.article,
            content='父评论'
        )

        # 清除父评论创建时产生的通知
        Notification.objects.all().delete()

        # 创建回复评论（由 replier 发表）
        reply_comment = Comment.objects.create(
            author=self.replier,
            article=self.article,
            content='回复评论',
            parent=parent_comment
        )

        # 验证被回复者（commenter）收到通知
        commenter_notifications = Notification.objects.filter(
            user=self.commenter,
            notification_type='reply'
        )
        self.assertEqual(commenter_notifications.count(), 1)

        # 验证文章作者也收到通知
        author_notifications = Notification.objects.filter(
            user=self.article_author,
            notification_type='comment'
        )
        self.assertEqual(author_notifications.count(), 1)


class NotificationReadStatusTests(HypothesisTestCase):
    """通知已读状态属性测试套件"""

    def setUp(self):
        """每个测试前创建基础数据"""
        import uuid
        unique_id = uuid.uuid4().hex[:8]

        # 创建测试用户
        self.user = CustomUser.objects.create_user(
            username=f'testuser_{unique_id}',
            password='Testpass123!',
            email=f'test_{unique_id}@example.com'
        )

        # 获取JWT token
        refresh = RefreshToken.for_user(self.user)
        self.token = str(refresh.access_token)

    def tearDown(self):
        """每个测试后清理数据"""
        Notification.objects.all().delete()
        CustomUser.objects.all().delete()

    @given(
        notification_count=st.integers(min_value=1, max_value=10),
        notification_type=st.sampled_from(['comment', 'reply', 'announcement', 'mention'])
    )
    @hypothesis_settings(max_examples=100, deadline=None)
    def test_mark_single_notification_as_read(self, notification_count, notification_type):
        """通知已读状态 - 单个标记

        通知标记已读操作，该通知的 is_read 字段应变为 True
        """
        # 清除之前的通知
        Notification.objects.all().delete()

        # 创建多个未读通知
        notifications = []
        for i in range(notification_count):
            notification = Notification.objects.create(
                user=self.user,
                content=f'测试通知 {i}',
                notification_type=notification_type,
                is_read=False
            )
            notifications.append(notification)

        # 选择第一个通知进行标记
        target_notification = notifications[0]

        # 验证初始状态为未读
        self.assertFalse(target_notification.is_read)

        # 调用标记已读方法
        target_notification.mark_as_read()

        # 刷新数据库数据
        target_notification.refresh_from_db()

        # 断言：该通知应变为已读
        self.assertTrue(target_notification.is_read)

        # 断言：其他通知仍为未读
        for notification in notifications[1:]:
            notification.refresh_from_db()
            self.assertFalse(notification.is_read)

    @given(
        notification_count=st.integers(min_value=1, max_value=20)
    )
    @hypothesis_settings(max_examples=100, deadline=None)
    def test_mark_all_notifications_as_read(self, notification_count):
        """通知已读状态 - 批量标记

        批量标记已读操作，应更新所有未读通知
        """
        # 清除之前的通知
        Notification.objects.all().delete()

        # 创建多个未读通知
        notification_types = ['comment', 'reply', 'announcement', 'mention']
        for i in range(notification_count):
            Notification.objects.create(
                user=self.user,
                content=f'测试通知 {i}',
                notification_type=notification_types[i % len(notification_types)],
                is_read=False
            )

        # 验证初始状态：所有通知都是未读
        unread_count_before = Notification.objects.filter(
            user=self.user, is_read=False
        ).count()
        self.assertEqual(unread_count_before, notification_count)

        # 调用批量标记已读方法
        Notification.mark_multiple_as_read(self.user)

        # 断言：所有通知都应变为已读
        unread_count_after = Notification.objects.filter(
            user=self.user, is_read=False
        ).count()
        self.assertEqual(unread_count_after, 0)

        read_count = Notification.objects.filter(
            user=self.user, is_read=True
        ).count()
        self.assertEqual(read_count, notification_count)

    @given(
        notification_count=st.integers(min_value=1, max_value=15)
    )
    @hypothesis_settings(max_examples=100, deadline=None)
    def test_unread_count_accuracy(self, notification_count):
        """通知已读状态 - 未读数量准确性

        未读数量查询，返回的数量应等于数据库中未读通知的实际数量
        """
        # 清除之前的通知
        Notification.objects.all().delete()

        # 创建通知，一半已读一半未读
        read_count = notification_count // 2
        unread_count = notification_count - read_count

        for i in range(read_count):
            Notification.objects.create(
                user=self.user,
                content=f'已读通知 {i}',
                notification_type='announcement',
                is_read=True
            )

        for i in range(unread_count):
            Notification.objects.create(
                user=self.user,
                content=f'未读通知 {i}',
                notification_type='comment',
                is_read=False
            )

        # 查询未读数量
        actual_unread_count = Notification.objects.filter(
            user=self.user, is_read=False
        ).count()

        # 断言：未读数量应准确
        self.assertEqual(actual_unread_count, unread_count)

    def test_mark_read_idempotent(self):
        """测试标记已读操作的幂等性"""
        # 创建一个通知
        notification = Notification.objects.create(
            user=self.user,
            content='测试通知',
            notification_type='comment',
            is_read=False
        )

        # 第一次标记已读
        notification.mark_as_read()
        notification.refresh_from_db()
        self.assertTrue(notification.is_read)

        # 第二次标记已读（应该仍然是已读状态）
        notification.mark_as_read()
        notification.refresh_from_db()
        self.assertTrue(notification.is_read)

    def test_unread_count_api_endpoint(self):
        """测试未读数量 API 端点"""
        from rest_framework.test import APIClient

        # 清除之前的通知
        Notification.objects.all().delete()

        # 创建一些未读通知
        for i in range(5):
            Notification.objects.create(
                user=self.user,
                content=f'测试通知 {i}',
                notification_type='comment',
                is_read=False
            )

        # 创建一些已读通知
        for i in range(3):
            Notification.objects.create(
                user=self.user,
                content=f'已读通知 {i}',
                notification_type='announcement',
                is_read=True
            )

        # 调用 API
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        url = reverse('notification-unread-count')
        response = client.get(url)

        # 断言
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 5)


class NotificationSocketTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = CustomUser.objects.create_user(username='receiver')
        cls.disabled = CustomUser.objects.create_user(username='disabled', is_active=False)
        cls.mine = Notification.objects.create(user=cls.user, content='mine', notification_type='system')
        cls.other = Notification.objects.create(user=cls.disabled, content='other', notification_type='system')

    async def test_inactive_user_cannot_connect(self):
        from channels.testing import WebsocketCommunicator
        from .consumers import NotificationConsumer

        token = RefreshToken.for_user(self.disabled).access_token
        socket = WebsocketCommunicator(NotificationConsumer.as_asgi(), f'/ws/?token={token}')
        self.assertEqual(await socket.connect(), (False, 4002))
        await socket.disconnect()

    async def test_invalid_messages_and_read_ownership(self):
        from channels.testing import WebsocketCommunicator
        from .consumers import NotificationConsumer

        token = RefreshToken.for_user(self.user).access_token
        socket = WebsocketCommunicator(NotificationConsumer.as_asgi(), f'/ws/?token={token}')
        self.assertTrue((await socket.connect())[0])
        try:
            self.assertEqual((await socket.receive_json_from())['user_id'], self.user.pk)
            await socket.send_json_to([])
            for pk in [True, {}, 'invalid', 2**64, self.other.pk]:
                await socket.send_json_to({'type': 'mark_read', 'notification_id': pk})
            await socket.send_json_to({'type': 'ping'})
            self.assertEqual(await socket.receive_json_from(), {'type': 'pong'})
            self.assertFalse(await Notification.objects.filter(is_read=True).aexists())
            await socket.send_json_to({'type': 'mark_read', 'notification_id': str(self.mine.pk)})
            await socket.send_json_to({'type': 'ping'})
            self.assertEqual(await socket.receive_json_from(), {'type': 'pong'})
            await self.mine.arefresh_from_db()
            self.assertTrue(self.mine.is_read)
        finally:
            await socket.disconnect()
