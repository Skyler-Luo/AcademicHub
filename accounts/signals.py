from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Group

from .models import CustomUser


@receiver(post_save, sender=CustomUser)
def assign_user_group(sender, instance, created, **kwargs):
    """自动为新用户分配权限"""
    if created:  # 仅在新用户创建时执行
        if instance.role == "visitor":
            group, _ = Group.objects.get_or_create(name='访客')
            instance.groups.add(group)
        elif instance.role == "user":
            group, _ = Group.objects.get_or_create(name='普通用户')
            instance.groups.add(group)
        elif instance.role == "admin":
            group, _ = Group.objects.get_or_create(name='管理员')
            instance.groups.add(group)
