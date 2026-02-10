from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DocumentViewSet

router = DefaultRouter()
router.register(r'', DocumentViewSet, basename='document')  # 文档直接挂在 /api/documents/ 下

urlpatterns = [
    path('', include(router.urls)),
]
