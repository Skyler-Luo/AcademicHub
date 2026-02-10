from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    自定义权限，只允许文档的作者或管理员编辑它。
    """

    def has_object_permission(self, request, view, obj):
        # 读取权限允许任何请求，
        # 所以我们总是允许 GET, HEAD 或 OPTIONS 请求。
        if request.method in permissions.SAFE_METHODS:
            return True

        # 管理员拥有所有权限
        if request.user.is_staff or getattr(request.user, 'role', None) == 'admin':
            return True

        # 写入权限只允许文档的作者。
        return obj.author == request.user