from django.http import FileResponse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import IsAuthenticated

from .models import Document, validate_file_type
from .permissions import IsAuthorOrReadOnly
from .serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    """文档管理视图集"""
    queryset = Document.objects.select_related('author')
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {'file_type': ['exact', 'in'], 'author': ['exact'], 'id': ['exact']}
    search_fields = ['description', 'file']
    ordering_fields = ['upload_time', 'id']
    ordering = ['-upload_time', '-id']

    def perform_create(self, serializer):
        """上传文件时自动判断文件类型，验证通过后保存文件"""
        file = self.request.FILES.get('file')  # 获取上传的文件
        if file:
            file_type = validate_file_type(file)  # 获取文件类型
            serializer.save(file=file, file_type=file_type, author=self.request.user)  # 保存文件和文件类型
        else:
            raise ValidationError("No file provided.")

    def perform_update(self, serializer):
        file = serializer.validated_data.get('file')
        if file:
            serializer.save(file_type=validate_file_type(file))
        else:
            serializer.save()

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """提供文件下载接口"""
        document = self.get_object()
        if not document.file:
            raise NotFound("文件不存在。")
        try:
            file = document.file.open('rb')
        except FileNotFoundError as exc:
            raise NotFound("文件不存在。") from exc
        return FileResponse(file, as_attachment=True, filename=document.file.name.rsplit('/', 1)[-1])
