from rest_framework import serializers
from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    """文档上传序列化器"""
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    author_name = serializers.CharField(source='author.username', read_only=True)
    description = serializers.CharField(required=True, allow_blank=False)

    class Meta:
        model = Document
        fields = ['id', 'file', 'file_type', 'upload_time', 'description', 'file_url', 'author', 'author_name']
        read_only_fields = ['id', 'file_type', 'upload_time', 'file_url', 'author', 'author_name']

    def validate_description(self, value):
        normalized = value.strip()
        if not normalized:
            raise serializers.ValidationError("文件描述不能为空。")
        return normalized
