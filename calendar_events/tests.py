"""日程事件测试套件"""
from datetime import datetime, timedelta
from django.urls import reverse
from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from hypothesis import given, strategies as st, settings, assume
from hypothesis.extra.django import TestCase as HypothesisTestCase
from notifications.models import Notification
from .models import Event, EventType

CustomUser = get_user_model()


class EventTests(APITestCase):
    """日程事件功能测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试管理员用户
        cls.admin_user = CustomUser.objects.create_user(
            username='admin_user',
            password='Testpass123!',
            email='admin@example.com',
            role='admin'
        )
        # 创建普通用户
        cls.normal_user = CustomUser.objects.create_user(
            username='normal_user',
            password='Testpass123!',
            email='normal@example.com',
            role='user'
        )
        cls.meeting_type, _ = EventType.objects.get_or_create(
            slug="meeting",
            defaults={"name": "组会", "color": "#409eff", "is_active": True, "sort_order": 1},
        )
        cls.seminar_type, _ = EventType.objects.get_or_create(
            slug="seminar",
            defaults={"name": "研讨会", "color": "#67c23a", "is_active": True, "sort_order": 2},
        )
        cls.deadline_type, _ = EventType.objects.get_or_create(
            slug="deadline",
            defaults={"name": "截止日期", "color": "#f56c6c", "is_active": True, "sort_order": 3},
        )
        cls.other_type, _ = EventType.objects.get_or_create(
            slug="other",
            defaults={"name": "其他", "color": "#909399", "is_active": True, "sort_order": 99},
        )
        # 创建测试事件
        cls.event = Event.objects.create(
            title='测试事件',
            description='测试描述',
            event_type=cls.meeting_type,
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=2),
            location='会议室A',
            creator=cls.admin_user
        )

    def setUp(self):
        # 默认使用管理员token
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_create_event(self):
        """测试管理员创建事件"""
        url = reverse('event-list')
        data = {
            'title': '新事件',
            'description': '新描述',
            'event_type_id': self.seminar_type.id,
            'start_time': (timezone.now() + timedelta(days=2)).isoformat(),
            'end_time': (timezone.now() + timedelta(days=2, hours=2)).isoformat(),
            'location': '会议室B'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Event.objects.count(), 2)
        self.assertEqual(response.data['event_type']['id'], self.seminar_type.id)
        self.assertEqual(response.data['creator']['id'], self.admin_user.id)

    def test_calendar_overlap_includes_ongoing_events(self):
        day = timezone.localdate()
        self.event.start_time = timezone.now() - timedelta(days=2)
        self.event.end_time = timezone.now() + timedelta(days=1)
        self.event.save()
        params = {'start_date': day, 'end_date': day}
        url = reverse('event-list')
        self.assertEqual(self.client.get(url, params).data['count'], 0)
        self.assertEqual(self.client.get(url, {**params, 'overlap': 'true'}).data['count'], 1)

    def test_role_admin_can_reactivate_types_hidden_from_regular_users(self):
        url = reverse('event-type-detail', args=[self.meeting_type.pk])
        self.assertFalse(self.admin_user.is_staff)
        self.assertEqual(self.client.patch(url, {'is_active': False}, format='json').status_code, 200)
        regular = APIClient()
        regular.force_authenticate(self.normal_user)
        self.assertEqual(regular.get(url).status_code, 404)
        types = self.client.get(reverse('event-type-list')).data
        self.assertIn(self.meeting_type.pk, [item['id'] for item in types])
        self.assertEqual(self.client.patch(url, {'is_active': True}, format='json').status_code, 200)
        self.assertEqual(regular.get(url).status_code, 200)

    def test_inactive_event_type_can_be_kept_but_not_newly_assigned(self):
        EventType.objects.filter(pk=self.meeting_type.pk).update(is_active=False)
        payload = {'event_type_id': self.meeting_type.pk}
        detail = reverse('event-detail', args=[self.event.pk])
        self.assertEqual(self.client.patch(detail, payload, format='json').status_code, 200)
        response = self.client.post(reverse('event-list'), {
            **payload, 'title': '新日程', 'start_time': self.event.start_time.isoformat(),
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('event_type_id', response.data)

    def test_event_type_can_be_cleared_and_invalid_values_are_rejected(self):
        url = reverse('event-detail', args=[self.event.pk])
        for changes in ({'event_type_id': 999999},
                        {'start_time': (self.event.end_time + timedelta(hours=1)).isoformat()},
                        {'end_time': (self.event.start_time - timedelta(hours=1)).isoformat()}):
            with self.subTest(changes=changes):
                self.assertEqual(self.client.patch(url, changes, format='json').status_code, 400)
        response = self.client.patch(url, {'event_type_id': None}, format='json')
        self.assertEqual(response.status_code, 200)
        self.event.refresh_from_db()
        self.assertIsNone(self.event.event_type_id)

    def test_invalid_date_filters(self):
        for params in ({'start_date': '2026-02-30'},
                       {'start_date': '2026-03-01', 'end_date': '2026-02-28'}):
            self.assertEqual(self.client.get(reverse('event-list'), params).status_code, 400)

    def test_rescheduling_reenables_reminder(self):
        self.event.upcoming_notified_at = timezone.now()
        self.event.save()
        url = reverse('event-detail', args=[self.event.pk])
        response = self.client.patch(url, {
            'start_time': (timezone.now() + timedelta(minutes=15)).isoformat()
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.event.refresh_from_db()
        self.assertTrue(self.event.notify_on_create_sent)
        self.assertIsNone(self.event.upcoming_notified_at)
        call_command('send_event_reminders')
        self.event.refresh_from_db()
        self.assertIsNotNone(self.event.upcoming_notified_at)

    def test_get_event_list(self):
        """测试获取事件列表"""
        url = reverse('event-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)

    def test_get_event_detail(self):
        """测试获取事件详情"""
        url = reverse('event-detail', args=[self.event.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], '测试事件')

    def test_update_event(self):
        """测试管理员更新事件"""
        url = reverse('event-detail', args=[self.event.id])
        data = {'title': '更新后的标题'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.event.refresh_from_db()
        self.assertEqual(self.event.title, '更新后的标题')

    def test_delete_event(self):
        """测试管理员删除事件"""
        # 创建一个临时事件用于删除测试
        temp_event = Event.objects.create(
            title='临时事件',
            event_type=self.other_type,
            start_time=timezone.now() + timedelta(days=3),
            creator=self.admin_user
        )
        url = reverse('event-detail', args=[temp_event.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_normal_user_cannot_create_event(self):
        """测试普通用户无法创建事件"""
        # 切换到普通用户
        refresh = RefreshToken.for_user(self.normal_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('event-list')
        data = {
            'title': '普通用户事件',
            'event_type_id': self.meeting_type.id,
            'start_time': (timezone.now() + timedelta(days=2)).isoformat()
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_normal_user_can_read_events(self):
        """测试普通用户可以读取事件"""
        # 切换到普通用户
        refresh = RefreshToken.for_user(self.normal_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('event-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_date_range_filter(self):
        """测试日期范围筛选"""
        # 创建不同日期的事件
        past_event = Event.objects.create(
            title='过去事件',
            event_type=self.meeting_type,
            start_time=timezone.now() - timedelta(days=10),
            creator=self.admin_user
        )
        future_event = Event.objects.create(
            title='未来事件',
            event_type=self.seminar_type,
            start_time=timezone.now() + timedelta(days=10),
            creator=self.admin_user
        )
        
        url = reverse('event-list')
        # 筛选未来7天内的事件
        start_date = timezone.now().date().isoformat()
        end_date = (timezone.now() + timedelta(days=7)).date().isoformat()
        
        response = self.client.get(url, {'start_date': start_date, 'end_date': end_date})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回的事件在日期范围内
        for event in response.data['results']:
            event_date = datetime.fromisoformat(event['start_time'].replace('Z', '+00:00')).date()
            self.assertGreaterEqual(event_date, datetime.fromisoformat(start_date).date())
            self.assertLessEqual(event_date, datetime.fromisoformat(end_date).date())


class EventNotificationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = CustomUser.objects.create_user(
            username='event_notify_admin',
            password='Testpass123!',
            email='event_notify_admin@example.com',
            role='admin'
        )
        cls.normal_user = CustomUser.objects.create_user(
            username='event_notify_user',
            password='Testpass123!',
            email='event_notify_user@example.com',
            role='user'
        )
        cls.meeting_type, _ = EventType.objects.get_or_create(
            slug="meeting",
            defaults={"name": "组会", "color": "#409eff", "is_active": True, "sort_order": 1},
        )

    def test_event_creation_sends_notification(self):
        Notification.objects.all().delete()
        event = Event.objects.create(
            title='通知事件',
            event_type=self.meeting_type,
            start_time=timezone.now() + timedelta(days=2),
            creator=self.admin_user
        )
        self.assertTrue(
            Notification.objects.filter(
                user=self.normal_user,
                content__contains=event.title,
                notification_type='system'
            ).exists()
        )
        self.assertFalse(
            Notification.objects.filter(
                user=self.admin_user,
                content__contains=event.title,
                notification_type='system'
            ).exists()
        )

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_email_reminder_sent_once_to_each_active_recipient_after_commit(self):
        CustomUser.objects.create(username='inactive', is_active=False, email='off@example.com')
        CustomUser.objects.create(username='noemail')
        Event.objects.create(title='Seminar', creator=self.admin_user,
                             start_time=timezone.now() + timedelta(minutes=10))
        with self.captureOnCommitCallbacks(execute=True):
            call_command('send_event_reminders')
            call_command('send_event_reminders')
            self.assertFalse(mail.outbox)
        self.assertCountEqual([m.to for m in mail.outbox], [[self.admin_user.email], [self.normal_user.email]])
        self.assertTrue(all('Seminar' in m.body for m in mail.outbox))

    def test_event_reminder_command_sends_notification(self):
        Notification.objects.all().delete()
        event = Event.objects.create(
            title='临近提醒事件',
            event_type=self.meeting_type,
            start_time=timezone.now() + timedelta(minutes=10),
            creator=self.admin_user
        )
        Notification.objects.all().delete()
        call_command('send_event_reminders')
        self.assertEqual(
            Notification.objects.filter(
                user=self.normal_user,
                content__contains=event.title,
                notification_type='system'
            ).count(),
            1
        )
        event.refresh_from_db()
        self.assertIsNotNone(event.upcoming_notified_at)
        call_command('send_event_reminders')
        self.assertEqual(
            Notification.objects.filter(
                user=self.normal_user,
                content__contains=event.title,
                notification_type='system'
            ).count(),
            1
        )


class EventPropertyTests(HypothesisTestCase):
    """日程事件属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证日程事件功能的正确性
    """
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 创建测试管理员用户
        cls.admin_user = CustomUser.objects.create_user(
            username='event_prop_admin',
            password='Testpass123!',
            email='event_prop_admin@example.com',
            role='admin'
        )
        # 创建普通用户
        cls.normal_user = CustomUser.objects.create_user(
            username='event_prop_user',
            password='Testpass123!',
            email='event_prop_user@example.com',
            role='user'
        )
        cls.meeting_type, _ = EventType.objects.get_or_create(
            slug="meeting",
            defaults={"name": "组会", "color": "#409eff", "is_active": True, "sort_order": 1},
        )
        cls.seminar_type, _ = EventType.objects.get_or_create(
            slug="seminar",
            defaults={"name": "研讨会", "color": "#67c23a", "is_active": True, "sort_order": 2},
        )
        cls.deadline_type, _ = EventType.objects.get_or_create(
            slug="deadline",
            defaults={"name": "截止日期", "color": "#f56c6c", "is_active": True, "sort_order": 3},
        )
        cls.other_type, _ = EventType.objects.get_or_create(
            slug="other",
            defaults={"name": "其他", "color": "#909399", "is_active": True, "sort_order": 99},
        )
    
    @classmethod
    def tearDownClass(cls):
        Event.objects.filter(creator__in=[cls.admin_user, cls.normal_user]).delete()
        cls.admin_user.delete()
        cls.normal_user.delete()
        super().tearDownClass()
    
    def setUp(self):
        # 每个测试前清理事件数据
        Event.objects.filter(creator__in=[self.admin_user, self.normal_user]).delete()

    @given(
        days_offset=st.integers(min_value=0, max_value=365),
        range_days=st.integers(min_value=1, max_value=30)
    )
    @settings(max_examples=100, deadline=None)
    def test_event_date_range_filter(self, days_offset, range_days):
        """日历事件日期范围
        
        日历事件查询，返回的事件应在请求的日期范围内
        """
        from rest_framework.test import APIClient
        
        client = APIClient()
        refresh = RefreshToken.for_user(self.admin_user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 计算日期范围
        base_date = timezone.now()
        start_date = (base_date + timedelta(days=days_offset)).date()
        end_date = (base_date + timedelta(days=days_offset + range_days)).date()
        
        # 创建在范围内的事件
        in_range_event = Event.objects.create(
            title='范围内事件',
            event_type=self.meeting_type,
            start_time=timezone.make_aware(
                datetime.combine(start_date + timedelta(days=range_days // 2), datetime.min.time())
            ),
            creator=self.admin_user
        )
        
        # 创建在范围外的事件（之前）
        before_range_event = Event.objects.create(
            title='范围前事件',
            event_type=self.seminar_type,
            start_time=timezone.make_aware(
                datetime.combine(start_date - timedelta(days=5), datetime.min.time())
            ),
            creator=self.admin_user
        )
        
        # 创建在范围外的事件（之后）
        after_range_event = Event.objects.create(
            title='范围后事件',
            event_type=self.deadline_type,
            start_time=timezone.make_aware(
                datetime.combine(end_date + timedelta(days=5), datetime.min.time())
            ),
            creator=self.admin_user
        )
        
        # 发起带日期范围的请求
        url = reverse('event-list')
        response = client.get(url, {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat()
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证返回的所有事件都在日期范围内
        results = response.data.get('results', response.data)
        for event_data in results:
            event_start = datetime.fromisoformat(
                event_data['start_time'].replace('Z', '+00:00')
            ).date()
            self.assertGreaterEqual(
                event_start, start_date,
                f"事件日期 {event_start} 应该 >= 开始日期 {start_date}"
            )
            self.assertLessEqual(
                event_start, end_date,
                f"事件日期 {event_start} 应该 <= 结束日期 {end_date}"
            )
        
        # 验证范围内事件被返回
        result_ids = [e['id'] for e in results]
        self.assertIn(in_range_event.id, result_ids, "范围内事件应该被返回")
        
        # 验证范围外事件不被返回
        self.assertNotIn(before_range_event.id, result_ids, "范围前事件不应该被返回")
        self.assertNotIn(after_range_event.id, result_ids, "范围后事件不应该被返回")
        
        # 清理
        in_range_event.delete()
        before_range_event.delete()
        after_range_event.delete()
    
    @given(
        user_role=st.sampled_from(['user', 'admin']),
        title=st.text(
            alphabet=st.characters(blacklist_categories=['Cc', 'Cs'], blacklist_characters='\x00\r\n'),
            min_size=1, 
            max_size=50
        ).filter(lambda x: x.strip() and '\x00' not in x),
        event_type=st.sampled_from(['meeting', 'seminar', 'deadline', 'other'])
    )
    @settings(max_examples=100, deadline=None)
    def test_event_creation_permission(self, user_role, title, event_type):
        """事件创建权限
        
        事件创建请求，只有管理员角色的用户才能成功创建
        """
        from rest_framework.test import APIClient
        
        client = APIClient()
        
        # 根据角色选择用户
        if user_role == 'admin':
            user = self.admin_user
        else:
            user = self.normal_user
        
        refresh = RefreshToken.for_user(user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 准备创建事件的数据
        url = reverse('event-list')
        data = {
            'title': title[:100],
            'event_type_id': EventType.objects.filter(slug=event_type).values_list('id', flat=True).first(),
            'start_time': (timezone.now() + timedelta(days=1)).isoformat()
        }
        
        # 记录创建前的事件数量
        initial_count = Event.objects.count()
        
        # 发起创建请求
        response = client.post(url, data, format='json')
        
        if user_role == 'admin':
            # 管理员应该能成功创建
            self.assertEqual(
                response.status_code, status.HTTP_201_CREATED,
                f"管理员创建事件应该成功，但返回 {response.status_code}: {response.data}"
            )
            self.assertEqual(Event.objects.count(), initial_count + 1, "事件数量应该增加1")
            
            # 清理创建的事件
            Event.objects.filter(id=response.data['id']).delete()
        else:
            # 普通用户应该被拒绝
            self.assertEqual(
                response.status_code, status.HTTP_403_FORBIDDEN,
                f"普通用户创建事件应该被拒绝，但返回 {response.status_code}"
            )
            self.assertEqual(Event.objects.count(), initial_count, "事件数量不应该变化")
    
    @given(
        user_role=st.sampled_from(['user', 'admin']),
        new_title=st.text(
            alphabet=st.characters(blacklist_categories=['Cc', 'Cs'], blacklist_characters='\x00\r\n'),
            min_size=1, 
            max_size=50
        ).filter(lambda x: x.strip() and '\x00' not in x)
    )
    @settings(max_examples=100, deadline=None)
    def test_event_update_permission(self, user_role, new_title):
        """事件更新权限
        
        事件更新请求，只有管理员或创建者才能成功更新
        """
        from rest_framework.test import APIClient
        
        # 创建一个测试事件
        test_event = Event.objects.create(
            title='待更新事件',
            event_type=self.meeting_type,
            start_time=timezone.now() + timedelta(days=1),
            creator=self.admin_user
        )
        
        client = APIClient()
        
        # 根据角色选择用户
        if user_role == 'admin':
            user = self.admin_user
        else:
            user = self.normal_user
        
        refresh = RefreshToken.for_user(user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 发起更新请求 - 使用 strip() 处理标题，因为数据库可能会去除末尾空格
        url = reverse('event-detail', args=[test_event.id])
        clean_title = new_title[:100].strip() or new_title[:100]  # 保留至少原始值
        data = {'title': clean_title}
        response = client.patch(url, data, format='json')
        
        if user_role == 'admin':
            # 管理员应该能成功更新
            self.assertEqual(
                response.status_code, status.HTTP_200_OK,
                f"管理员更新事件应该成功，但返回 {response.status_code}"
            )
            test_event.refresh_from_db()
            # 比较时使用 strip()，因为数据库可能会去除末尾空格
            self.assertEqual(test_event.title.strip(), clean_title.strip())
        else:
            # 普通用户应该被拒绝
            self.assertEqual(
                response.status_code, status.HTTP_403_FORBIDDEN,
                f"普通用户更新事件应该被拒绝，但返回 {response.status_code}"
            )
        
        # 清理
        test_event.delete()
    
    @given(user_role=st.sampled_from(['user', 'admin']))
    @settings(max_examples=50, deadline=None)
    def test_event_delete_permission(self, user_role):
        """事件删除权限
        
        事件删除请求，只有管理员或创建者才能成功删除
        """
        from rest_framework.test import APIClient
        
        # 创建一个测试事件
        test_event = Event.objects.create(
            title='待删除事件',
            event_type=self.meeting_type,
            start_time=timezone.now() + timedelta(days=1),
            creator=self.admin_user
        )
        event_id = test_event.id
        
        client = APIClient()
        
        # 根据角色选择用户
        if user_role == 'admin':
            user = self.admin_user
        else:
            user = self.normal_user
        
        refresh = RefreshToken.for_user(user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # 发起删除请求
        url = reverse('event-detail', args=[event_id])
        response = client.delete(url)
        
        if user_role == 'admin':
            # 管理员应该能成功删除
            self.assertEqual(
                response.status_code, status.HTTP_204_NO_CONTENT,
                f"管理员删除事件应该成功，但返回 {response.status_code}"
            )
            self.assertFalse(Event.objects.filter(id=event_id).exists())
        else:
            # 普通用户应该被拒绝
            self.assertEqual(
                response.status_code, status.HTTP_403_FORBIDDEN,
                f"普通用户删除事件应该被拒绝，但返回 {response.status_code}"
            )
            # 清理（如果事件还存在）
            Event.objects.filter(id=event_id).delete()
