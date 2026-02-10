from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.views import UserViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', UserViewSet.as_view({'post': 'create'}), name='user-register'),
    path('admin/api/', UserViewSet.as_view({'get': 'list'}), name='admin-api'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='user-login'),
    path('profile/', UserViewSet.as_view({'get': 'profile'}), name='user-profile'),
]
