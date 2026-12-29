from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.password_reset import RequestPasswordReset, ConfirmPasswordReset
from accounts.views import UserViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('password-reset/', RequestPasswordReset.as_view(), name='request-password-reset'),
    path('password-reset/confirm/', ConfirmPasswordReset.as_view(), name='confirm-password-reset'),
    path('register/', UserViewSet.as_view({'post': 'create'}), name='user-register'),
    path('admin/api/', UserViewSet.as_view({'get': 'list'}), name='admin-api'),
    path('login/', UserViewSet.as_view({'post': 'login'}), name='user-login'),
    path('profile/', UserViewSet.as_view({'get': 'profile'}), name='user-profile'),
]
