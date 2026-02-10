from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    """用户管理"""
    fieldsets = UserAdmin.fieldsets + (
        ("详细信息", {"fields": ("avatar", "bio", "school_name", "major", "role")}),
    )
    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")  # 按角色筛选
    search_fields = ("username", "email", "school_name", "major")  # 搜索功能

    def save_model(self, request, obj, form, change):
        """在管理员面板修改用户角色时自动更新用户组"""
        super().save_model(request, obj, form, change)
        if change:  # 仅在修改时执行
            obj.groups.clear()  # 清空旧用户组
            if obj.role == "visitor":
                group, _ = Group.objects.get_or_create(name="访客")
                obj.groups.add(group)
            elif obj.role == "user":
                group, _ = Group.objects.get_or_create(name="普通用户")
                obj.groups.add(group)
            elif obj.role == "admin":
                group, _ = Group.objects.get_or_create(name="管理员")
                obj.groups.add(group)


admin.site.register(CustomUser, CustomUserAdmin)
