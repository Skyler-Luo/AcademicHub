import re

from autoslug import AutoSlugField
from django.db import models
from django.utils import timezone
from django.utils.html import strip_tags
from markdown_it import MarkdownIt
from markdownx.models import MarkdownxField

from accounts.models import CustomUser


class Tag(models.Model):
    """文章标签
    
    Attributes:
        text: 标签文本，最大长度60
    """
    text = models.CharField(max_length=60, verbose_name="标签", unique=True)

    class Meta:
        ordering = ['-id']
        verbose_name = "标签"
        verbose_name_plural = "标签"

    def __str__(self):
        return self.text


class Category(models.Model):
    """文章分类"""
    title = models.CharField(max_length=100, verbose_name="分类名称")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "分类"
        verbose_name_plural = "分类"

    def __str__(self):
        return self.title


class CoverImage(models.Model):
    """文章封面图"""
    content = models.ImageField(upload_to='cover/%Y%m%d', verbose_name="封面图")
    uploaded_at = models.DateTimeField(default=timezone.now, verbose_name="上传时间")

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = "封面图"
        verbose_name_plural = "封面图"

    def __str__(self):
        return f"CoverImage {self.id}"


class Article(models.Model):
    """博客文章"""
    author = models.ForeignKey(
        CustomUser, null=False, on_delete=models.CASCADE,
        related_name='articles', verbose_name="作者"
    )
    category = models.ForeignKey(
        Category, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='articles', verbose_name="分类"
    )
    tags = models.ManyToManyField(
        Tag, blank=True, related_name='articles', verbose_name="标签"
    )
    cover_image = models.ForeignKey(
        CoverImage, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='articles', verbose_name="封面图"
    )
    # 两种状态：草稿和已发布
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('published', '已发布'),
    )
    title = models.CharField(max_length=100, verbose_name="标题",
        help_text="文章标题，最长100个字符")
    slug = AutoSlugField(
        populate_from='title',
        unique=True,
        always_update=False,
        verbose_name="URL别名"
    )
    summary = models.CharField(max_length=200, blank=True, verbose_name="摘要")
    body = MarkdownxField(verbose_name="正文")
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='draft', verbose_name="状态"
    )
    published_at = models.DateTimeField(null=True, blank=True, verbose_name="发布时间")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    # SEO 字段
    meta_keywords = models.CharField(max_length=255, blank=True, verbose_name="关键字")
    meta_description = models.CharField(max_length=255, blank=True, verbose_name="描述")
    # 互动数据
    like_count = models.PositiveIntegerField(default=0, verbose_name="点赞数")
    view_count = models.PositiveIntegerField(default=0, verbose_name="浏览量")
    word_count = models.PositiveIntegerField(default=0, verbose_name="字数")

    class Meta:
        ordering = [models.F('published_at').desc(nulls_last=True), '-created_at']
        indexes = [
            models.Index(fields=['-published_at', 'status']),
            models.Index(fields=['view_count']),
            models.Index(fields=['like_count']),
            models.Index(fields=['author']),
        ]
        verbose_name = "文章"
        verbose_name_plural = "文章"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """自动处理发布时间、摘要和字数统计"""
        
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()

        # 自动生成摘要
        if not self.summary:
            self.summary = self.generate_summary()
        
        # 自动统计字数
        self.word_count = self.calculate_word_count()

        super().save(*args, **kwargs)

    @classmethod
    def visible_to(cls, user):
        """已发布文章公开，草稿仅作者和超级管理员可见。"""
        if user.is_superuser:
            return cls.objects.all()
        visible = models.Q(status='published')
        if user.is_authenticated:
            visible |= models.Q(author=user)
        return cls.objects.filter(visible)

    def is_published(self):
        """判断文章是否已发布"""
        return self.status == 'published'

    def get_md(self):
        """将 Markdown 转换为 HTML 并返回目录"""
        md = MarkdownIt()
        # 解析 Markdown 内容
        md_body = md.render(self.body)

        # 生成目录
        toc = self.generate_toc(self.body)

        return md_body, toc

    def generate_toc(self, markdown_text):
        """根据 Markdown 文本生成目录"""
        md = MarkdownIt()
        tokens = md.parse(markdown_text)
        toc = []

        for token in tokens:
            if token.type == 'heading_open':
                level = token.tag[1:]  # 获取标题的级别
                content = tokens[tokens.index(token) + 1].content  # 获取标题的文本
                toc.append((level, content))

        return toc

    def generate_summary(self, max_length=100):
        """从 Markdown 正文中提取纯文本并生成摘要"""
        md = MarkdownIt()
        html = md.render(self.body)
        text = strip_tags(html)
        text = re.sub(r'\s+', ' ', text)  # 移除多余的空格和换行
        return text[:max_length].strip() + '...' if len(text) > max_length else text
    
    def calculate_word_count(self):
        """计算文章字数（中英文混合,包含代码和公式）
        
        统计 Markdown 内容字数,排除语法标记:
        - 代码块内容计入,但 ```语言名 标记不计入
        - 公式内容计入,但 $ 标记不计入
        - 链接文本计入,但 []() 标记不计入
        """
        if not self.body:
            return 0
        
        text = self.body.strip()
        
        # 移除代码块标记,保留内容
        # ```python\ncode\n``` -> code
        text = re.sub(r'```[\w]*\n', '', text)
        text = re.sub(r'```', '', text)
        
        # 移除公式标记,保留内容
        # $formula$ -> formula
        text = re.sub(r'\$', '', text)
        
        # 移除链接标记,保留文本
        # [text](url) -> text
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        
        # 移除图片标记
        # ![alt](url) -> 
        text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', '', text)
        
        # 移除其他Markdown标记
        text = re.sub(r'[#*_~`>-]', '', text)
        
        # 统计中文字符数
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        
        # 统计英文单词数和数字
        text_without_chinese = re.sub(r'[\u4e00-\u9fff]', '', text)
        english_words = len(re.findall(r'\b[a-zA-Z0-9]+\b', text_without_chinese))
        
        # 总字数 = 中文字符数 + 英文单词数
        return chinese_chars + english_words

    def increment_likes(self):
        """原子操作增加点赞数"""
        Article.objects.filter(pk=self.pk).update(
            like_count=models.F('like_count') + 1)
        self.refresh_from_db()

    def increment_views(self):
        """原子操作增加浏览量"""
        Article.objects.filter(pk=self.pk).update(
            view_count=models.F('view_count') + 1)
        self.refresh_from_db()


class ArticleLike(models.Model):
    """文章点赞模型
    
    记录用户对文章的点赞关系
    """
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='article_likes',
        verbose_name="用户"
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name="文章"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="点赞时间")
    
    class Meta:
        unique_together = ['user', 'article']
        ordering = ['-created_at']
        verbose_name = "文章点赞"
        verbose_name_plural = "文章点赞"
    
    def __str__(self):
        return f"{self.user.username} 点赞 {self.article.title}"


class ArticleFavorite(models.Model):
    """文章收藏模型
    
    记录用户对文章的收藏关系
    """
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='article_favorites',
        verbose_name="用户"
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name="文章"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="收藏时间")
    
    class Meta:
        unique_together = ['user', 'article']
        ordering = ['-created_at']
        verbose_name = "文章收藏"
        verbose_name_plural = "文章收藏"
    
    def __str__(self):
        return f"{self.user.username} 收藏 {self.article.title}"
