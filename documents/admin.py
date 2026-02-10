from django.contrib import admin
from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """文档管理"""
    list_display = ('id', 'file', 'upload_time', 'description', 'file_url')
    search_fields = ('file',)
    list_filter = ('upload_time',)
