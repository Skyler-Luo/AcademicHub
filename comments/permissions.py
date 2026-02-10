from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    """允许用户查看自己的数据，但只允许修改自己的数据"""
    message = 'You must be the owner to update.'

    def safe_methods_or_owner(self, request, func):
        if request.method in SAFE_METHODS:
            return True

        return func()

    def has_permission(self, request, view):
        return self.safe_methods_or_owner(
            request,
            lambda: request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        return self.safe_methods_or_owner(
            request,
            lambda: obj.author == request.user
        )


class IsOwnerOrAdminOrReadOnly(BasePermission):
    """允许作者或管理员修改/删除，其他用户只读

    用于评论等需要管理员权限的资源
    """
    message = 'You must be the owner or admin to modify.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        # 作者可以修改/删除
        if obj.author == request.user:
            return True
        # 管理员可以修改/删除
        if hasattr(request.user, 'role') and request.user.role == 'admin':
            return True
        return False
