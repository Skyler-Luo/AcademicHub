from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsSelfOrReadOnly(BasePermission):
    """允许用户查看自己的数据，但只允许修改自己的数据"""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True  # GET、HEAD、OPTIONS 请求允许任何用户访问

        # 只允许修改当前登录的用户数据
        return obj == request.user
