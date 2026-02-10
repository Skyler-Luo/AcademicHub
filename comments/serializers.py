from rest_framework import serializers
import base64
import uuid
import os
import logging
import traceback
from django.core.files.base import ContentFile
from django.conf import settings

from comments.models import Comment, CommentImage
from accounts.serializers import UserDescSerializer

# 创建日志器
logger = logging.getLogger(__name__)

class CommentImageSerializer(serializers.ModelSerializer):
    """评论图片序列化器"""
    image_url = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()  # 添加 url 字段作为别名
    image_data = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = CommentImage
        fields = ['id', 'image', 'image_url', 'url', 'image_data', 'uploaded_at']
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
    
    def create(self, validated_data):
        """处理 Base64 编码的图片数据"""
        image_data = validated_data.pop('image_data', None)
        
        if image_data:
            # 记录日志
            logger.info(f"处理图片数据，长度: {len(image_data)}")
            
            # 解码 Base64 图片数据
            try:
                # 忽略 data:image/jpeg;base64, 前缀
                if ';base64,' in image_data:
                    format, img_str = image_data.split(';base64,')
                    ext = format.split('/')[-1]
                    logger.info(f"检测到图片格式: {ext}")
                else:
                    img_str = image_data
                    ext = 'jpg'  # 默认扩展名
                    logger.info("使用默认jpg格式")
                
                # 生成唯一文件名
                filename = f"{uuid.uuid4()}.{ext}"
                logger.info(f"生成文件名: {filename}")
                
                # 确保目录存在
                upload_date = uuid.uuid4().hex[:8]  # 使用随机字符串作为子目录名
                upload_dir = os.path.join(settings.MEDIA_ROOT, 'comments', 'images', upload_date)
                os.makedirs(upload_dir, exist_ok=True)
                logger.info(f"创建目录: {upload_dir}")
                
                try:
                    # 保存图片文件
                    img_str = img_str.strip()  # 去除可能的空白字符
                    data = ContentFile(base64.b64decode(img_str), name=filename)
                    validated_data['image'] = data
                    logger.info(f"成功解码Base64数据并创建ContentFile")
                except Exception as decode_error:
                    logger.error(f"Base64解码失败: {decode_error}")
                    logger.error(traceback.format_exc())
                    # 如果解码失败，尝试添加padding
                    try:
                        # 添加缺失的padding
                        missing_padding = len(img_str) % 4
                        if missing_padding:
                            img_str += '=' * (4 - missing_padding)
                        data = ContentFile(base64.b64decode(img_str), name=filename)
                        validated_data['image'] = data
                        logger.info("通过添加padding成功解码Base64数据")
                    except Exception as padding_error:
                        logger.error(f"添加padding后仍解码失败: {padding_error}")
                        raise serializers.ValidationError(f"Base64解码失败: {str(padding_error)}")
            except Exception as e:
                logger.error(f"图片数据处理失败: {e}")
                logger.error(traceback.format_exc())
                raise serializers.ValidationError(f"图片数据无效: {str(e)}")
        else:
            logger.warning("没有提供图片数据")
        
        try:
            instance = super().create(validated_data)
            logger.info(f"成功创建图片记录: {instance.id}")
            return instance
        except Exception as create_error:
            logger.error(f"创建图片记录失败: {create_error}")
            logger.error(traceback.format_exc())
            raise serializers.ValidationError(f"创建图片记录失败: {str(create_error)}")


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
    article_id = serializers.IntegerField(write_only=True, allow_null=False, required=True)
    
    parent = CommentChildrenSerializer(read_only=True)
    parent_id = serializers.IntegerField(write_only=True, allow_null=True, required=False)
    parent_author = serializers.SerializerMethodField()

    # 子回复列表
    replies = CommentChildrenSerializer(many=True, read_only=True, source='children')

    # 时间别名，前端可直接使用 created_at
    created_at = serializers.DateTimeField(source='created', read_only=True)
    
    # 添加图片和表情支持
    images = CommentImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=serializers.CharField(),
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

    
    def create(self, validated_data):
        uploaded_images = validated_data.pop('uploaded_images', [])
        emojis_data = validated_data.pop('emojis', {})
        
        # 设置是否包含图片和表情的标志
        validated_data['has_image'] = bool(uploaded_images)
        validated_data['has_emoji'] = bool(emojis_data)
        
        # 处理表情数据
        if emojis_data:
            validated_data['emojis'] = emojis_data
        
        # 创建评论
        instance = super().create(validated_data)
        
        # 处理图片 - 在事务中确保图片被保存
        if uploaded_images:
            logger.info(f"开始处理 {len(uploaded_images)} 张图片")
            self._process_images(instance, uploaded_images)
            # 刷新实例以获取最新的图片关系
            instance.refresh_from_db()
            logger.info(f"评论 {instance.id} 最终图片数量: {instance.images.count()}")
        
        return instance
    
    def update(self, instance, validated_data):
        # 更新时剔除 parent 字段
        validated_data.pop('parent_id', None)
        
        uploaded_images = validated_data.pop('uploaded_images', [])
        emojis_data = validated_data.pop('emojis', None)
        
        # 更新是否包含图片和表情的标志
        if uploaded_images:
            validated_data['has_image'] = True
        
        if emojis_data is not None:
            validated_data['has_emoji'] = bool(emojis_data)
            validated_data['emojis'] = emojis_data
        
        # 更新评论
        instance = super().update(instance, validated_data)
        
        # 处理图片
        if uploaded_images:
            self._process_images(instance, uploaded_images)
        
        return instance
    
    def _process_images(self, comment_instance, image_data_list):
        """处理评论图片"""
        logger.info(f"处理评论 {comment_instance.id} 的 {len(image_data_list)} 张图片")
        
        for index, image_data in enumerate(image_data_list):
            logger.info(f"处理第 {index+1} 张图片")
            
            # 图片数据有效性检查
            if not image_data or len(image_data) < 100:  # 简单的长度检查
                logger.warning(f"图片 {index+1} 数据无效，跳过")
                continue
                
            # 记录图片数据样本以便调试
            sample = image_data[:50] + "..." if len(image_data) > 50 else image_data
            logger.info(f"图片 {index+1} 数据样本: {sample}")
                
            # 传递 context 以便生成完整的 URL
            image_serializer = CommentImageSerializer(
                data={'image_data': image_data},
                context=self.context
            )
            try:
                if image_serializer.is_valid():
                    image_instance = image_serializer.save()
                    comment_instance.images.add(image_instance)
                    logger.info(f"图片 {index+1} 保存成功，ID: {image_instance.id}, URL: {image_instance.image.url if image_instance.image else 'None'}")
                else:
                    logger.error(f"图片 {index+1} 验证失败: {image_serializer.errors}")
            except Exception as e:
                logger.error(f"处理图片 {index+1} 时出错: {e}")
                logger.error(traceback.format_exc())
