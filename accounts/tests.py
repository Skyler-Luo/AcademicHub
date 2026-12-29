from io import BytesIO
from tempfile import TemporaryDirectory

from PIL import Image
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from hypothesis import given, strategies as st, settings
from hypothesis.extra.django import TestCase as HypothesisTestCase

CustomUser = get_user_model()


class UserAuthenticationTests(APITestCase):
    """用户认证完整测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='testuser',
            password='Testpass123!',
            email='test@example.com'
        )

    def setUp(self):
        # 获取JWT token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    @override_settings(FRONTEND_URL='https://hub.example.com',
                       EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_recovery_requires_an_object(self):
        response = APIClient().post(reverse('request-password-reset'), [], format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(len(mail.outbox), 0)

    def test_dotted_username_profile_and_optional_email(self):
        response = self.client.post('/api/accounts/register/', {
            'username': 'first.last', 'password': 'Demo-registration-47', 'email': 'person@example.com'
        })
        self.assertEqual(response.status_code, 201)
        self.assertNotIn('email', response.data)
        user = CustomUser.objects.get(username='first.last')
        self.assertEqual(user.email, 'person@example.com')
        url = reverse('user-info', args=[user.username])
        self.assertEqual(self.client.patch(url, {'bio': 'other'}).status_code, 403)
        self.client.force_authenticate(user)
        self.assertEqual(self.client.patch(url, {'bio': 'updated'}).data['bio'], 'updated')

    @override_settings(FRONTEND_URL='https://hub.example.com',
                       EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_password_recovery_once_and_old_session_revoked(self):
        old_refresh = str(RefreshToken.for_user(self.user))
        request_url = reverse('request-password-reset')
        confirm_url = reverse('confirm-password-reset')
        recovery = APIClient()
        wrong = recovery.post(request_url, {'username': 'other', 'email': self.user.email})
        self.assertEqual(len(mail.outbox), 0)
        correct = recovery.post(request_url, {'username': self.user.username, 'email': self.user.email})
        self.assertEqual((correct.status_code, correct.data), (200, wrong.data))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        link = next(line for line in mail.outbox[0].body.splitlines() if line.startswith('https://'))
        self.assertTrue(link.startswith('https://hub.example.com/reset-password#'))
        uid, token = link.split('#')[1].split('/')
        password = 'A-long-passphrase-453!'
        params = dict(uid=uid, token=token, new_password1=password, new_password2=password)
        self.assertEqual(recovery.post(confirm_url, {**params, 'new_password2': 'bad'}).status_code, 400)
        self.assertEqual(recovery.post(confirm_url, params).status_code, 204)
        self.assertEqual(recovery.post(confirm_url, params).status_code, 400)
        self.assertEqual(self.client.get('/api/accounts/profile/').status_code, 401)
        self.assertEqual(recovery.post('/api/token/refresh/', {'refresh': old_refresh}).status_code, 401)
        self.assertEqual(recovery.post('/api/token/', {
            'username': self.user.username, 'password': password
        }).status_code, 200)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.dummy.EmailBackend')
    def test_password_recovery_disabled_without_email_service(self):
        result = self.client.post(reverse('request-password-reset'), {
            'username': self.user.username, 'email': self.user.email
        })
        self.assertEqual(result.data, {'enabled': False})

    def test_anonymous_account_actions_require_login(self):
        self.client.credentials()
        for url in ('/api/accounts/profile/', '/api/accounts/users/profile/',
                    reverse('admin-api'), reverse('user-sorted')):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 401)
        response = self.client.post(reverse('user-change-password'), {
            'old_password': 'oldPassword', 'new_password': 'newPassword'
        })
        self.assertEqual(response.status_code, 401)

    def test_valid_login(self):
        """测试有效用户名密码登录"""
        test_data = {
            'username': 'testuser',
            'password': 'Testpass123!'
        }
        response = self.client.post(reverse('user-login'), test_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_invalid_password(self):
        """测试错误密码登录"""
        test_data = {
            'username': 'testuser',
            'password': 'WrongPassword123!'
        }
        response = self.client.post(reverse('user-login'), test_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_nonexistent_user(self):
        """测试不存在的用户登录"""
        test_data = {
            'username': 'nonexistent_user',
            'password': 'Testpass123!'
        }
        response = self.client.post(reverse('user-login'), test_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_registration(self):
        """测试新用户注册流程"""
        test_data = {
            'username': 'newuser',
            'password': 'Testpass123!',
            'email': 'new@example.com',
            'role': 'student'
        }
        response = self.client.post(reverse('user-register'), test_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CustomUser.objects.count(), 2)

    def test_role_based_access(self):
        """测试不同角色用户的权限差异"""
        # 创建管理员用户
        admin_user = CustomUser.objects.create_superuser(
            username='admin',
            password='Adminpass123!',
            email='admin@example.com'
        )

        # 普通用户访问管理接口
        response = self.client.get(reverse('admin-api'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # 管理员用户访问
        refresh = RefreshToken.for_user(admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        response = self.client.get(reverse('admin-api'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_avatar_upload(self):
        """测试用户头像上传功能"""
        image = BytesIO()
        Image.new('RGB', (8, 8)).save(image, format='PNG')
        avatar = SimpleUploadedFile('avatar.png', image.getvalue(), content_type='image/png')
        with TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            response = self.client.patch(
                reverse('user-info', kwargs={'username': self.user.username}),
                {'avatar': avatar},
                format='multipart'
            )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('avatar', response.data)

    def test_missing_credentials(self):
        """测试缺少登录凭证"""
        # 缺少密码
        test_data = {'username': 'testuser'}
        response = self.client.post(reverse('user-login'), test_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # 缺少用户名
        test_data = {'password': 'Testpass123!'}
        response = self.client.post(reverse('user-login'), test_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_authentication_scenarios(self):
        """用户认证边界条件测试"""
        # 有效登录
        valid_data = {
            'username': 'testuser',
            'password': 'Testpass123!'
        }
        response = self.client.post(reverse('user-login'), valid_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

        # 用户不存在
        invalid_user_data = {
            'username': 'nonexistent',
            'password': 'Testpass123!'
        }
        response = self.client.post(reverse('user-login'), invalid_user_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # 密码错误
        wrong_pass_data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        response = self.client.post(reverse('user-login'), wrong_pass_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ChangePasswordPropertyTests(HypothesisTestCase):
    """
    密码修改属性测试
    """

    def setUp(self):
        """每个测试前创建用户并设置认证"""
        super().setUp()
        self.api_client = APIClient()
        # 清理之前的用户
        CustomUser.objects.filter(username='pwdtestuser').delete()
        self.user = CustomUser.objects.create_user(
            username='pwdtestuser',
            password='Testpass123!',
            email='pwdtest@example.com'
        )
        refresh = RefreshToken.for_user(self.user)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    @given(
        wrong_password=st.text(min_size=1, max_size=50).filter(lambda x: x != 'Testpass123!')
    )
    @settings(max_examples=100, deadline=None)
    def test_change_password_with_wrong_old_password_fails(self, wrong_password):
        """
        *For any* 密码修改请求，如果原密码不正确，系统应拒绝修改并返回错误
        """
        # 使用错误的原密码尝试修改
        data = {
            'old_password': wrong_password,
            'new_password': 'NewPassword123!'
        }
        response = self.api_client.post(reverse('user-change-password'), data, format='json')
        
        # 应该返回 400 错误
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # 验证密码未被修改 - 原密码仍然有效
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('Testpass123!'))

    @given(
        new_password=st.text(
            alphabet=st.characters(whitelist_categories=('L', 'N', 'P', 'S'), blacklist_characters='\r\n\t\x00'),
            min_size=6, 
            max_size=50
        ).filter(lambda x: x.strip() and x != 'Testpass123!')
    )
    @settings(max_examples=100, deadline=None)
    def test_change_password_with_correct_old_password_succeeds(self, new_password):
        """
        *For any* 有效的新密码（不含控制字符），当原密码正确时，密码应成功修改
        """
        # 使用正确的原密码修改
        data = {
            'old_password': 'Testpass123!',
            'new_password': new_password
        }
        response = self.api_client.post(reverse('user-change-password'), data, format='json')
        
        # 应该返回 200 成功
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证密码已被修改
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))
