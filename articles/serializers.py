from django.db import transaction
from rest_framework import serializers
from articles.models import Article, Category, Tag, CoverImage, ArticleLike, ArticleFavorite
from accounts.serializers import UserDescSerializer
from comments.serializers import CommentSerializer


class TagSerializer(serializers.ModelSerializer):
    """标签序列化器"""

    def check_tag_obj_exists(self, validated_data):
        text = validated_data.get('text')
        if Tag.objects.filter(text=text).exists():
            raise serializers.ValidationError(f"Tag with text {text} exists.")

    def create(self, validated_data):
        self.check_tag_obj_exists(validated_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        self.check_tag_obj_exists(validated_data)
        return super().update(instance, validated_data)

    class Meta:
        model = Tag
        fields = ['id', 'text']


class CategorySerializer(serializers.ModelSerializer):
    """分类的序列化器"""
    url = serializers.HyperlinkedIdentityField(view_name='category-detail')

    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ['created_at']


class ArticleCategoryDetailSerializer(serializers.ModelSerializer):
    """用于分类详情中嵌套展示文章简略信息"""
    url = serializers.HyperlinkedIdentityField(view_name='article-detail')

    class Meta:
        model = Article
        fields = ['url', 'title']


class CategoryDetailSerializer(serializers.ModelSerializer):
    """分类详情，包含该分类下的文章列表"""
    articles = ArticleCategoryDetailSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'title', 'created_at', 'articles']


class CoverImageSerializer(serializers.ModelSerializer):
    """封面图序列化器"""
    url = serializers.HyperlinkedIdentityField(view_name='coverimage-detail')
    image = serializers.ImageField(source='content', read_only=True)

    class Meta:
        model = CoverImage
        fields = ['id', 'url', 'image', 'uploaded_at']


class TagListField(serializers.ListField):
    child = serializers.CharField(max_length=60)

    def to_representation(self, value):
        return [tag.text for tag in value.all()]


class ArticleBaseSerializer(serializers.HyperlinkedModelSerializer):
    """
    文章序列化器父类，用于文章的创建、更新和列表展示
    """
    id = serializers.IntegerField(read_only=True)
    author = UserDescSerializer(read_only=True)
    # 分类字段：嵌套显示和对应的外键ID
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True, allow_null=True, required=False)
    # 标签字段：若标签不存在则自动创建
    tags = TagListField(required=False)
    # 封面图：嵌套显示和对应的外键ID
    cover_image = CoverImageSerializer(read_only=True)
    cover_image_id = serializers.IntegerField(write_only=True, allow_null=True, required=False)
    slug = serializers.CharField(read_only=True)
    status = serializers.ChoiceField(choices=Article.STATUS_CHOICES, default='draft')
    published_at = serializers.DateTimeField(read_only=True)
    meta_keywords = serializers.CharField(required=False, allow_blank=True)
    meta_description = serializers.CharField(required=False, allow_blank=True)
    like_count = serializers.IntegerField(read_only=True)
    view_count = serializers.IntegerField(read_only=True)
    comment_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()
    favorite_count = serializers.SerializerMethodField()

    default_error_messages = {
        'incorrect_cover_image_id': 'CoverImage with id {value} not exists.',
        'incorrect_category_id': 'Category with id {value} not exists.',
        'default': 'No more message here..'
    }

    def check_obj_exists_or_fail(self, model, value, message='default'):
        if not self.default_error_messages.get(message):
            message = 'default'
        if value is not None and not model.objects.filter(id=value).exists():
            self.fail(message, value=value)

    def validate_cover_image_id(self, value):
        self.check_obj_exists_or_fail(
            model=CoverImage,
            value=value,
            message='incorrect_cover_image_id'
        )
        return value

    def validate_category_id(self, value):
        self.check_obj_exists_or_fail(
            model=Category,
            value=value,
            message='incorrect_category_id'
        )
        return value

    @staticmethod
    def resolve_tags(validated_data):
        if 'tags' in validated_data:
            validated_data['tags'] = [
                Tag.objects.get_or_create(text=text)[0]
                for text in dict.fromkeys(validated_data['tags'])
            ]

    @transaction.atomic
    def create(self, validated_data):
        self.resolve_tags(validated_data)
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        self.resolve_tags(validated_data)
        return super().update(instance, validated_data)

    def get_comment_count(self, obj):
        return obj.list_comments if hasattr(obj, 'list_comments') else obj.comments.count()

    def get_is_liked(self, obj):
        """检查当前用户是否已点赞该文章"""
        if hasattr(obj, 'user_liked'):
            return obj.user_liked
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return ArticleLike.objects.filter(user=request.user, article=obj).exists()
        return False

    def get_is_favorited(self, obj):
        """检查当前用户是否已收藏该文章"""
        if hasattr(obj, 'user_favorited'):
            return obj.user_favorited
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return ArticleFavorite.objects.filter(user=request.user, article=obj).exists()
        return False

    def get_favorite_count(self, obj):
        """获取文章的收藏数"""
        if hasattr(obj, 'list_favorites'):
            return obj.list_favorites
        return ArticleFavorite.objects.filter(article=obj).count()

    class Meta:
        model = Article
        fields = '__all__'
        extra_kwargs = {'body': {'write_only': True}}


class ArticleSerializer(ArticleBaseSerializer):
    """用于文章创建/更新的序列化器"""

    class Meta(ArticleBaseSerializer.Meta):
        model = Article
        fields = '__all__'


class ArticleDetailSerializer(ArticleBaseSerializer):
    """文章详细信息序列化器，包含Markdown转换后的HTML和评论信息"""
    body = serializers.CharField(read_only=True, max_length=None)  # 覆盖父类的 write_only 设置，无长度限制
    body_html = serializers.SerializerMethodField()
    toc_html = serializers.SerializerMethodField()
    comments = CommentSerializer(many=True, read_only=True)

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        if request and request.query_params.get('include_comments') == 'false':
            fields.pop('comments', None)
        return fields

    def get_body_html(self, obj):
        md_body, _ = obj.get_md()
        return md_body

    def get_toc_html(self, obj):
        _, toc = obj.get_md()
        return toc

    class Meta(ArticleBaseSerializer.Meta):
        model = Article
        fields = '__all__'
        extra_kwargs = {}  # 清除父类的 body write_only 设置
