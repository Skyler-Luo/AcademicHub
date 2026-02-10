from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CommentViewSet

router = DefaultRouter()
router.register(r'', CommentViewSet, basename='comment')  # 评论直接挂在 /api/comments/ 下

urlpatterns = [
    path('', include(router.urls)),
]
