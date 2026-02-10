from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models import Q
from rest_framework import status, generics
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

from accounts.permissions import IsSelfOrReadOnly
from accounts.serializers import (
    UserDetailSerializer, UserLoginSerializer, UserRegisterSerializer, 
    UserSerializer, ChangePasswordSerializer
)

CustomUser = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    用户视图集，提供完整的用户管理功能：
    - 用户注册/登录
    - 个人资料管理
    - 管理员用户管理
    - 自动分配用户组
    - 安全权限控制
    """
    queryset = CustomUser.objects.all().order_by('username')
    serializer_class = UserRegisterSerializer
    lookup_field = 'username'

    def get_permissions(self):
        """根据请求方法设置权限"""
        if self.request.method == "POST":
            self.permission_classes = [AllowAny]
        else:
            self.permission_classes = [IsAuthenticatedOrReadOnly, IsSelfOrReadOnly]
        return super().get_permissions()

    def perform_create(self, serializer):
        """创建用户时自动分配'普通用户'组"""
        user = serializer.save()
        if not user.is_superuser:
            normal_group, _ = Group.objects.get_or_create(name="普通用户")
            user.groups.add(normal_group)

    def list(self, request, *args, **kwargs):
        """限制普通用户访问列表视图，支持搜索"""
        if not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        
        # 支持搜索功能
        queryset = self.get_queryset()
        search = request.query_params.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(email__icontains=search)
            )
        
        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = UserDetailSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = UserDetailSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        """处理用户登录"""
        serializer = UserLoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        })

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def profile(self, request):
        """获取当前登录用户的个人信息"""
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)

    @action(detail=True, methods=['get', 'patch'])
    def info(self, request, username=None):
        """处理用户个人资料获取和更新"""
        try:
            user = self.get_object()
        except CustomUser.DoesNotExist:
            raise NotFound(detail="User not found.")

        if user != request.user and not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)

        if request.method == 'PATCH':
            serializer = UserDetailSerializer(user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        
        serializer = UserDetailSerializer(user)
        return Response(serializer.data)

    @action(detail=False)
    def sorted(self, request):
        """获取按用户名降序排列的用户列表"""
        users = CustomUser.objects.all().order_by('-username')

        page = self.paginate_queryset(users)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(users, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['put'])
    def update_info(self, request, username=None):
        """更新用户信息（例如头像、简介等）"""
        try:
            user = CustomUser.objects.get(username=username)
        except CustomUser.DoesNotExist:
            raise NotFound(detail="User not found.")

        # 如果用户不允许修改自己的信息（基于权限），返回403
        if request.user != user and not request.user.is_superuser:
            return Response({"detail": "You do not have permission to update this user."},
                            status=status.HTTP_403_FORBIDDEN)

        # 反序列化并更新用户数据
        serializer = UserDetailSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        """修改当前用户密码"""
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            
            # 发送密码修改成功的系统通知
            from notifications.utils import create_and_push_notification
            from django.utils import timezone
            
            create_and_push_notification(
                user=request.user,
                content=f"您的密码已于 {timezone.now().strftime('%Y年%m月%d日 %H:%M')} 成功修改。如非本人操作，请立即联系管理员。",
                notification_type='system'
            )
            
            return Response({"detail": "密码修改成功"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        # 验证用户名和密码
        user = authenticate(username=username, password=password)
        if user is None:
            return Response({'error': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)

        # 生成JWT令牌
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })
