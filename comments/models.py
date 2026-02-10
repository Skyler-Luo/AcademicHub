from django.db import models
from django.utils import timezone
import json
from articles.models import Article
from accounts.models import CustomUser


class CommentImage(models.Model):
    """评论图片模型"""
    image = models.ImageField(upload_to='comments/images/%Y%m%d/', verbose_name="图片")
    uploaded_at = models.DateTimeField(default=timezone.now, verbose_name="上传时间")
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = "评论图片"
        verbose_name_plural = "评论图片"
    
    def __str__(self):
        return f"CommentImage {self.id}"


class Comment(models.Model):
    """评论模型"""
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name="作者",
    )

    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name="文章",
    )

    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='children',
        verbose_name="父评论",
    )

    content = models.TextField(verbose_name="评论内容")
    created = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    
    # 新增字段：评论图片、表情
    images = models.ManyToManyField(CommentImage, blank=True, related_name='comments', verbose_name="图片")
    _emojis = models.TextField(default="{}", blank=True, null=True, db_column="emojis", verbose_name="表情数据JSON")
    has_image = models.BooleanField(default=False, verbose_name="是否包含图片")
    has_emoji = models.BooleanField(default=False, verbose_name="是否包含表情")
    # 点赞计数
    like_count = models.PositiveIntegerField(default=0, verbose_name="点赞数")

    class Meta:
        ordering = ['-created']
        verbose_name = "评论"
        verbose_name_plural = "评论"

    def __str__(self):
        return self.content[:20]
        
    @property
    def emojis(self):
        if not self._emojis:
            return {}
        try:
            return json.loads(self._emojis)
        except (ValueError, TypeError):
            return {}

    @emojis.setter
    def emojis(self, value):
        if value is None:
            self._emojis = '{}'
        else:
            self._emojis = json.dumps(value)


class CommentLike(models.Model):
    """评论点赞模型

    记录用户对评论的点赞关系
    """
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='comment_likes',
        verbose_name="用户"
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name="评论"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="点赞时间")

    class Meta:
        unique_together = ['user', 'comment']
        ordering = ['-created_at']
        verbose_name = "评论点赞"
        verbose_name_plural = "评论点赞"

    def __str__(self):
        return f"{self.user.username} 点赞评论 {self.comment.id}"
