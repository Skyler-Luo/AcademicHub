"""通过站点配置的前端地址和 Django 单次令牌重置密码。"""
from collections.abc import Mapping

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView


class RecoveryForm(PasswordResetForm):
    username = forms.CharField(max_length=150)

    def get_users(self, email):
        return (user for user in super().get_users(email)
                if user.username == self.cleaned_data['username'])


class RecoveryThrottle(AnonRateThrottle):
    scope = 'password_reset'
    rate = '5/hour'


class ConfirmThrottle(AnonRateThrottle):
    scope = 'password_reset_confirm'
    rate = '20/hour'


class RequestPasswordReset(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [RecoveryThrottle]

    def post(self, request):
        if not settings.FRONTEND_URL or settings.EMAIL_BACKEND == 'django.core.mail.backends.dummy.EmailBackend':
            return Response({'enabled': False})
        if not isinstance(request.data, Mapping):
            raise serializers.ValidationError({'detail': '请提交用户名和邮箱。'})
        form = RecoveryForm(request.data)
        if not form.is_valid():
            raise serializers.ValidationError(form.errors)
        form.save(
            domain_override=settings.FRONTEND_URL,
            subject_template_name='accounts/reset_subject.txt',
            email_template_name='accounts/reset_email.txt',
        )
        # 不通过响应透露用户名、邮箱是否已绑定。
        return Response({'enabled': True})


class ResetParameters(serializers.Serializer):
    uid = serializers.CharField(max_length=32)
    token = serializers.CharField(max_length=128)
    new_password1 = serializers.CharField(trim_whitespace=False, max_length=4096)
    new_password2 = serializers.CharField(trim_whitespace=False, max_length=4096)


class ConfirmPasswordReset(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ConfirmThrottle]

    @transaction.atomic
    def post(self, request):
        params = ResetParameters(data=request.data)
        params.is_valid(raise_exception=True)
        data = params.validated_data
        User = get_user_model()
        invalid = serializers.ValidationError({'detail': '重置链接无效或已过期，请重新申请。'})
        try:
            pk = int(urlsafe_base64_decode(data['uid']))
            if not 0 < pk < 2**63:
                raise invalid
            user = User.objects.select_for_update().get(pk=pk, is_active=True)
        except (ValueError, TypeError, OverflowError, User.DoesNotExist):
            raise invalid
        if not default_token_generator.check_token(user, data['token']):
            raise invalid
        form = SetPasswordForm(user, data)
        if not form.is_valid():
            raise serializers.ValidationError(form.errors)
        form.save()
        return Response(status=204)
