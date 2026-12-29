import base64
import binascii
import uuid

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from rest_framework import serializers

from accounts.serializers import UserDescSerializer
from articles.models import Article
from comments.models import Comment, CommentImage


class CommentImageField(serializers.ImageField):
    """解码并校验图片，使用实际文件格式作为扩展名。"""

    def to_internal_value(self, data):
        if not isinstance(data, str):
            raise serializers.ValidationError('图片数据无效')
        encoded = data.partition(';base64,')[2] if ';base64,' in data else data
        encoded = encoded.strip()
        if len(encoded) > 4 * ((5 * 1024 * 1024 + 2) // 3):
            raise serializers.ValidationError('图片大小不能超过 5MB')
        try:
            content = base64.b64decode(encoded + '=' * (-len(encoded) % 4), validate=True)
        except (ValueError, binascii.Error):
            raise serializers.ValidationError('图片数据无效')
        if len(content) > 5 * 1024 * 1024:
            raise serializers.ValidationError('图片大小不能超过 5MB')
        image = super().to_internal_value(SimpleUploadedFile('image.png', content))
        image.name = f'{uuid.uuid4()}.{image.image.format.lower()}'
        return image


class CommentImageSerializer(serializers.ModelSerializer):
    """评论图片序列化器"""
    image_url = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()  # 添加 url 字段作为别名
    
    class Meta:
        model = CommentImage
        fields = ['id', 'image', 'image_url', 'url', 'uploaded_at']
        read_only_fields = ['uploaded_at']
        extra_kwargs = {
            'image': {'write_only': True, 'required': False}  # 设置为非必需
        }
    
    def get_image_url(self, obj):
        """获取图片完整 URL"""
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            if request is not None:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
    
    def get_url(self, obj):
        """获取图片完整 URL（别名）"""
        return self.get_image_url(obj)


class CommentChildrenSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='comment-detail')
    author = UserDescSerializer(read_only=True)
    images = CommentImageSerializer(many=True, read_only=True)
    is_liked = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(source='created', read_only=True)
    parent_author = serializers.SerializerMethodField()
    parent_id = serializers.IntegerField(source='parent.id', read_only=True, allow_null=True)
    
    # 添加子回复列表，支持多层嵌套
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        exclude = [
            'parent',
            'article'
        ]
    
    def get_is_liked(self, obj):
        """检查当前用户是否已点赞该评论"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_parent_author(self, obj):
        """获取父评论作者用户名"""
        if obj.parent and obj.parent.author:
            return obj.parent.author.username
        return None
    
    def get_replies(self, obj):
        """递归获取子回复"""
        if hasattr(obj, 'children'):
            children = obj.children.all()
            if children:
                # 递归序列化子评论
                return CommentChildrenSerializer(children, many=True, context=self.context).data
        return []



class CommentSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='comment-detail')
    author = UserDescSerializer(read_only=True)
    
    article = serializers.HyperlinkedRelatedField(view_name='article-detail', read_only=True)
    article_id = serializers.IntegerField(write_only=True, min_value=1, max_value=2**63 - 1)
    content = serializers.CharField(allow_blank=True, required=False)
    
    parent = CommentChildrenSerializer(read_only=True)
    parent_id = serializers.IntegerField(write_only=True, allow_null=True, required=False, min_value=1, max_value=2**63 - 1)
    parent_author = serializers.SerializerMethodField()

    # 子回复列表
    replies = CommentChildrenSerializer(many=True, read_only=True, source='children')

    # 时间别名，前端可直接使用 created_at
    created_at = serializers.DateTimeField(source='created', read_only=True)
    
    # 添加图片和表情支持
    images = CommentImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=CommentImageField(),
        max_length=3,
        write_only=True,
        required=False
    )
    emojis = serializers.JSONField(required=False)
    
    # 点赞相关字段
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = '__all__'
        extra_kwargs = {
            'created': {'read_only': True},
            'has_image': {'read_only': True},
            'has_emoji': {'read_only': True},
            'like_count': {'read_only': True}
        }
    
    def get_is_liked(self, obj):
        """检查当前用户是否已点赞该评论"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_parent_author(self, obj):
        if obj.parent and obj.parent.author:
            return obj.parent.author.username
        return None

    
    def validate(self, attrs):
        article_id = attrs.get('article_id', getattr(self.instance, 'article_id', None))
        if self.instance and article_id != self.instance.article_id:
            raise serializers.ValidationError({'article_id': '不能更改评论所属文章'})
        if not Article.visible_to(self.context['request'].user).filter(pk=article_id).exists():
            raise serializers.ValidationError({'article_id': '文章不存在或不可访问'})
        if attrs.get('parent_id') and not Comment.objects.filter(
            pk=attrs['parent_id'], article_id=article_id
        ).exists():
            raise serializers.ValidationError({'parent_id': '回复的评论不属于当前文章'})
        images = attrs.get('uploaded_images', [])
        existing = self.instance.images.count() if self.instance else 0
        if existing + len(images) > 3:
            raise serializers.ValidationError({'uploaded_images': '最多上传 3 张图片'})
        if not attrs.get('content', getattr(self.instance, 'content', '')) and not images and not existing:
            raise serializers.ValidationError({'content': '请填写评论内容或上传图片'})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        images = validated_data.pop('uploaded_images', [])
        validated_data['has_image'] = bool(images)
        validated_data['has_emoji'] = bool(validated_data.get('emojis'))
        instance = super().create(validated_data)
        self._add_images(instance, images)
        return instance

    @transaction.atomic
    def update(self, instance, validated_data):
        validated_data.pop('parent_id', None)
        images = validated_data.pop('uploaded_images', [])
        if images:
            validated_data['has_image'] = True
        if 'emojis' in validated_data:
            validated_data['has_emoji'] = bool(validated_data['emojis'])
        instance = super().update(instance, validated_data)
        self._add_images(instance, images)
        return instance

    @staticmethod
    def _add_images(instance, images):
        for image in images:
            instance.images.add(CommentImage.objects.create(image=image))
