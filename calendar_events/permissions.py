"""日程事件权限类"""
from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    管理员可以创建/编辑/删除，普通用户只读
    """
    
    def has_permission(self, request, view):
        # 允许所有已认证用户读取
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        
        # 只有管理员可以创建/编辑/删除
        return request.user and request.user.is_authenticated and (
            request.user.is_staff or 
            getattr(request.user, 'role', None) == 'admin'
        )
    
    def has_object_permission(self, request, view, obj):
        # 允许所有已认证用户读取
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # 只有管理员或创建者可以编辑/删除
        return (
            request.user.is_staff or 
            getattr(request.user, 'role', None) == 'admin' or
            obj.creator == request.user
        )
