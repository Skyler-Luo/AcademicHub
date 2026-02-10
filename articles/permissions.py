from rest_framework import permissions


class IsAdminUserOrReadOnly(permissions.BasePermission):
    """
    仅管理员用户可进行修改
    其他用户仅可查看
    """

    def has_permission(self, request, view):
        # 对所有人允许 GET, HEAD or OPTIONS 请求.
        if request.method in permissions.SAFE_METHODS:
            return True

        # 仅管理员可进行其他操作
        return request.user.is_superuser


class IsAuthorOrAdminOrReadOnly(permissions.BasePermission):
    """
    文章作者或管理员可进行修改
    其他用户仅可查看
    """

    def has_permission(self, request, view):
        # 对所有人允许 GET, HEAD or OPTIONS 请求
        if request.method in permissions.SAFE_METHODS:
            return True
        # 需要登录才能创建
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        # 对所有人允许 GET, HEAD or OPTIONS 请求
        if request.method in permissions.SAFE_METHODS:
            return True
        # 仅作者或管理员可进行修改/删除
        return obj.author == request.user or request.user.is_superuser
