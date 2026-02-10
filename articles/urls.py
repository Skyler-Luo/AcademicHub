from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ArticleViewSet, CategoryViewSet, CoverImageViewSet, TagViewSet

router = DefaultRouter()
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'cover-images', CoverImageViewSet, basename='coverimage')
router.register(r'', ArticleViewSet, basename='article')  # 文章直接挂在 /api/articles/ 下

urlpatterns = [
    path('', include(router.urls)),
]
