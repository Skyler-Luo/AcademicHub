from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Document

CustomUser = get_user_model()


class DocumentTests(APITestCase):
    """文档功能测试套件"""

    @classmethod
    def setUpTestData(cls):
        # 创建测试用户
        cls.user = CustomUser.objects.create_user(
            username='testuser',
            password='Testpass123!',
            email='test@example.com'
        )
        # 创建测试文档
        cls.document = Document.objects.create(
            description='测试描述',
            file=SimpleUploadedFile('test.pdf', b'%PDF-1.4\n%EOF', content_type='application/pdf'),
            author=cls.user
        )

    def setUp(self):
        # 获取JWT token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_multi_type_filter_counts_before_pagination(self):
        for name, mime in [('photo.jpg', 'image/jpeg'), ('chart.png', 'image/png')]:
            Document.objects.create(description='image', author=self.user, file=name, file_type=mime)
        params = {'page_size': 1, 'file_type__in': 'image/jpeg,image/png'}
        url = reverse('document-list')
        pages = [self.client.get(url, {**params, 'page': page}).data for page in (1, 2)]
        self.assertEqual([page['count'] for page in pages], [2, 2])
        self.assertEqual({page['results'][0]['file_type'] for page in pages}, {'image/jpeg', 'image/png'})
        self.assertEqual(self.client.get(url, {'id': self.document.pk}).data['count'], 1)

    def test_replacing_file_updates_type_and_preserves_long_office_mime(self):
        mime = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        url = reverse('document-detail', args=[self.document.pk])
        response = self.client.patch(url, {
            'file': SimpleUploadedFile('paper.docx', b'test document', content_type=mime)
        }, format='multipart')
        self.assertEqual(response.status_code, 200)
        self.document.refresh_from_db()
        self.assertEqual(self.document.file_type, mime)
        self.assertGreaterEqual(Document._meta.get_field('file_type').max_length, len(mime))

    def test_create_document(self):
        """测试创建文档"""
        url = reverse('document-list')
        data = {
            'description': '新描述',
            'file': SimpleUploadedFile('new.pdf', b'%PDF-1.4\n%EOF', content_type='application/pdf')
        }
        response = self.client.post(url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Document.objects.count(), 2)

    def test_get_document_list(self):
        """测试获取文档列表"""
        url = reverse('document-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_document_detail(self):
        """测试获取文档详情"""
        url = reverse('document-detail', args=[self.document.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['description'], '测试描述')

    def test_update_document(self):
        """测试更新文档"""
        url = reverse('document-detail', args=[self.document.id])
        data = {
            'description': '更新后的描述'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.document.refresh_from_db()
        self.assertEqual(self.document.description, '更新后的描述')

    def test_delete_document(self):
        """测试删除文档"""
        url = reverse('document-detail', args=[self.document.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Document.objects.count(), 0)

    def test_document_permissions(self):
        """测试文档权限"""
        # 创建另一个用户
        other_user = CustomUser.objects.create_user(
            username='otheruser',
            password='Testpass123!',
            email='other@example.com'
        )
        other_refresh = RefreshToken.for_user(other_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {other_refresh.access_token}')

        # 使用其他用户的token尝试修改文档
        url = reverse('document-detail', args=[self.document.id])
        data = {'description': '尝试修改'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_size_is_reported_for_uploaded_file(self):
        url = reverse('document-detail', args=[self.document.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['file_size'], len(b'%PDF-1.4\n%EOF'))

    def test_missing_file_does_not_break_list_or_download(self):
        missing = Document.objects.create(
            author=self.user, description='原文件已丢失', file='documents/missing.pdf', file_type='application/pdf',
        )
        url = reverse('document-list')
        response = self.client.get(url, {'id': missing.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data['results'][0]['file_size'])
        download = self.client.get(reverse('document-download', args=[missing.id]))
        self.assertEqual(download.status_code, status.HTTP_404_NOT_FOUND)

    def test_document_download(self):
        """测试文档下载"""
        url = reverse('document-download', args=[self.document.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.addCleanup(response.close)
        self.assertEqual(b''.join(response.streaming_content), b'%PDF-1.4\n%EOF')
        self.assertTrue(response['Content-Disposition'].startswith('attachment; filename="test'))
        self.assertTrue(response['Content-Disposition'].endswith('.pdf"'))


from hypothesis import given, strategies as st, settings
from hypothesis.extra.django import TestCase as HypothesisTestCase
from rest_framework.test import APIClient


class DocumentPropertyTests(HypothesisTestCase):
    """文档模块属性测试套件
    
    使用 Hypothesis 进行属性基测试，验证资源模块的正确性
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = CustomUser.objects.create_user(
            username='doc_prop_user',
            password='Testpass123!',
            email='doc_prop@example.com'
        )
        cls.admin_user = CustomUser.objects.create_user(
            username='doc_prop_admin',
            password='Adminpass123!',
            email='doc_prop_admin@example.com',
            role='admin'
        )
        cls.other_user = CustomUser.objects.create_user(
            username='doc_prop_other',
            password='Testpass123!',
            email='doc_prop_other@example.com'
        )

    @classmethod
    def tearDownClass(cls):
        Document.objects.all().delete()
        cls.user.delete()
        cls.admin_user.delete()
        cls.other_user.delete()
        super().tearDownClass()

    def setUp(self):
        # 每个测试前清理文档数据
        Document.objects.all().delete()

    @given(
        file_content=st.binary(min_size=1, max_size=100),
        mime_type=st.sampled_from([
            'application/json',
            'application/xml',
            'text/html',
            'application/javascript',
            'image/bmp',
            'audio/mp3',
            'video/avi'
        ])
    )
    @settings(max_examples=100, deadline=None)
    def test_invalid_file_type_rejected(self, file_content, mime_type):
        """
        文件上传请求，如果文件类型不在允许列表中，系统应拒绝上传并返回验证错误
        """
        client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('document-list')
        
        # 创建一个不允许类型的文件
        file = SimpleUploadedFile(
            f'test_file.{mime_type.split("/")[-1]}',
            file_content,
            content_type=mime_type
        )
        
        data = {
            'file': file,
            'description': 'Test upload'
        }
        
        response = client.post(url, data, format='multipart')
        
        # 不允许的文件类型应该被拒绝 (400 Bad Request)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @given(
        file_content=st.binary(min_size=10, max_size=100),
        mime_type=st.sampled_from([
            'image/jpeg',
            'image/png',
            'application/pdf',
            'text/plain'
        ])
    )
    @settings(max_examples=100, deadline=None)
    def test_valid_file_type_accepted(self, file_content, mime_type):
        """
        允许类型的文件，系统应接受上传
        """
        client = APIClient()
        refresh = RefreshToken.for_user(self.user)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        url = reverse('document-list')
        
        # 为不同类型创建合适的文件内容
        if mime_type == 'application/pdf':
            content = b'%PDF-1.4\n%EOF'
        elif mime_type == 'image/jpeg':
            # 最小的有效 JPEG 头
            content = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'
        elif mime_type == 'image/png':
            # PNG 文件头
            content = b'\x89PNG\r\n\x1a\n' + file_content
        else:
            content = file_content
        
        ext = mime_type.split('/')[-1]
        if ext == 'jpeg':
            ext = 'jpg'
        
        file = SimpleUploadedFile(
            f'test_file.{ext}',
            content,
            content_type=mime_type
        )
        
        data = {
            'file': file,
            'description': 'Test upload'
        }
        
        response = client.post(url, data, format='multipart')
        
        # 允许的文件类型应该被接受
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 清理创建的文档
        if response.status_code == status.HTTP_201_CREATED:
            doc_id = response.data.get('id')
            if doc_id:
                Document.objects.filter(id=doc_id).delete()

    @given(
        user_type=st.sampled_from(['author', 'other', 'admin'])
    )
    @settings(max_examples=100, deadline=None)
    def test_resource_permission_control(self, user_type):
        """
        资源删除请求，只有上传者或管理员才能成功删除
        """
        client = APIClient()
        
        # 创建一个测试文档（由 self.user 创建）
        doc = Document.objects.create(
            description='Permission test doc',
            file=SimpleUploadedFile('perm_test.pdf', b'%PDF-1.4\n%EOF', content_type='application/pdf'),
            author=self.user
        )
        
        url = reverse('document-detail', args=[doc.id])
        
        # 根据用户类型设置认证
        if user_type == 'author':
            # 作者应该能删除
            refresh = RefreshToken.for_user(self.user)
            client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
            response = client.delete(url)
            self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        elif user_type == 'admin':
            # 管理员应该能删除
            refresh = RefreshToken.for_user(self.admin_user)
            client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
            response = client.delete(url)
            self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        else:
            # 其他用户不能删除
            refresh = RefreshToken.for_user(self.other_user)
            client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
            response = client.delete(url)
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
            # 清理
            doc.delete()
