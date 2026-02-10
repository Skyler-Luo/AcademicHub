from django.contrib.auth import get_user_model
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
        with open('media/avatars/7CE9E68139FF8B4F66CE28DDD6B0D16F.jpg', 'rb') as avatar:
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
    **Feature: internal-community, Property 15: 密码修改验证**
    **Validates: Requirements 5.8**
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
        Property 15: 密码修改验证
        *For any* 密码修改请求，如果原密码不正确，系统应拒绝修改并返回错误
        **Validates: Requirements 5.8**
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
        Property 15 补充: 正确原密码时密码修改成功
        *For any* 有效的新密码（不含控制字符），当原密码正确时，密码应成功修改
        **Validates: Requirements 5.8**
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
        
        # 重置密码以便下一次测试
        self.user.set_password('Testpass123!')
        self.user.save()
