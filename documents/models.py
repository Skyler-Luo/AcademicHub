import mimetypes
from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings


def get_file_type(file):
    """使用 mimetypes 获取文件的 MIME 类型

    :param file: 文件对象
    :return: MIME 类型
    """
    if hasattr(file, 'content_type'):
        return file.content_type
    mime_type, _ = mimetypes.guess_type(file.name)  # 获取 MIME 类型
    return mime_type


def validate_file_size(file):
    """文件大小验证器 - 限制单个文件最大 50MB
    
    :param file: 文件对象
    """
    max_size = 50 * 1024 * 1024  # 50MB
    if file.size > max_size:
        raise ValidationError(
            f"文件大小超过限制。最大允许 50MB，当前文件 {file.size / (1024 * 1024):.2f}MB。"
        )


def validate_file_type(file):
    """文件类型验证器 - 仅允许学术资源文件

    :param file: 文件对象
    :return: 文件的 MIME 类型
    """

    file_type = get_file_type(file)

    # 允许的学术资源 MIME 类型
    allowed_mime_types = [
        'image/jpeg', 'image/png', 'image/gif', 'image/webp',  # 图片
        'application/pdf',  # PDF 文档
        'application/msword',  # Word (.doc)
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',  # Word (.docx)
        'application/vnd.ms-excel',  # Excel (.xls)
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',  # Excel (.xlsx)
        'application/vnd.ms-powerpoint',  # PowerPoint (.ppt)
        'application/vnd.openxmlformats-officedocument.presentationml.presentation',  # PowerPoint (.pptx)
        'text/plain',  # 文本文件
        'text/markdown',  # Markdown
    ]

    if file_type not in allowed_mime_types:
        raise ValidationError(
            f"不支持的文件类型。仅支持: PDF、Word、Excel、PowerPoint、图片、文本。"
        )

    return file_type


class Document(models.Model):
    """学术资源文件模型 - 用于共享文档、图片等资料"""
    file = models.FileField(
        upload_to='documents/%Y/%m/%d/', 
        validators=[validate_file_size, validate_file_type], 
        verbose_name="文件",
        help_text="支持 PDF、Word、Excel、PowerPoint、图片、文本。最大 50MB。"
    )
    file_type = models.CharField(max_length=127, null=True, blank=True, verbose_name="文件类型")
    upload_time = models.DateTimeField(auto_now_add=True, verbose_name="上传时间")  # 上传时间
    description = models.TextField(blank=False, null=False, verbose_name="文件描述")  # 文件描述
    author = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE, verbose_name="上传者")

    class Meta:
        verbose_name = "文件"
        verbose_name_plural = "文件"
        ordering = ['-upload_time']  # 添加排序

    def save(self, *args, **kwargs):
        if not self.file_type and self.file:
            self.file_type = validate_file_type(self.file)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.file.name} uploaded at {self.upload_time}"

    @property
    def file_url(self):
        """获取文件的 URL"""
        return self.file.url if self.file else None
