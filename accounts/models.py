from django.contrib.auth.models import AbstractUser, Group
from django.db import models


class CustomUser(AbstractUser):
    """自定义用户模型"""

    USER_ROLES = (
        ("visitor", "访客"),
        ("user", "普通用户"),
        ("admin", "管理员"),
    )

    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="头像")
    bio = models.TextField(blank=True, null=True, verbose_name="个人简介")
    school_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="学校名称")
    major = models.CharField(max_length=255, blank=True, null=True, verbose_name="专业名称")
    role = models.CharField(max_length=10, choices=USER_ROLES, default='user', verbose_name="用户角色")

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = "用户"

    def __str__(self):
        return self.username

    def is_visitor(self):
        """判断用户是否为访客"""
        return self.role == "visitor"

    def is_admin(self):
        """判断用户是否为管理员"""
        return self.role == "admin"
