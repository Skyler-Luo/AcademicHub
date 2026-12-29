from django.contrib.auth import get_user_model, authenticate
from rest_framework import serializers
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

CustomUser = get_user_model()  # 获取自定义用户模型


class SessionRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        # 刷新也校验账号状态及密码变更，避免签出无法使用的访问令牌。
        JWTAuthentication().get_user(self.token_class(attrs['refresh']))
        return super().validate(attrs)


class UserDescSerializer(serializers.ModelSerializer):
    """文章列表等嵌套引用的用户信息序列化器"""

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'avatar', 'last_login', 'date_joined']


class UserRegisterSerializer(serializers.ModelSerializer):
    """用户注册序列化器"""
    url = serializers.SerializerMethodField()
    password = serializers.CharField(write_only=True, required=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ['url', 'id', 'username', 'password', 'email', 'avatar', 'bio', 'school_name', 'major']
        extra_kwargs = {
            'email': {'write_only': True, 'required': False, 'allow_blank': True},
            'avatar': {'required': False},
            'bio': {'required': False},
            'school_name': {'required': False},
            'major': {'required': False},
        }

    def validate_password(self, value):
        if not any(char.isalpha() for char in value):
            raise serializers.ValidationError("密码必须包含英文字符")
        return value

    def get_url(self, obj):
        return f"/api/accounts/users/{obj.username}/"

    def create(self, validated_data):
        """创建用户时自动哈希密码，并加入普通用户组"""

        password = validated_data.pop('password')
        return CustomUser.objects.create_user(password=password, **validated_data)

    def update(self, instance, validated_data):
        """支持用户信息更新"""
        if 'password' in validated_data:
            instance.set_password(validated_data.pop("password"))

        return super().update(instance, validated_data)


class UserDetailSerializer(serializers.ModelSerializer):
    """用户详细信息序列化器"""

    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email', 'avatar',
            'bio', 'school_name', 'major', 'last_login', 'date_joined',
            'is_staff', 'is_superuser', 'role'
        ]
        read_only_fields = ['is_staff', 'is_superuser', 'role']


class UserLoginSerializer(serializers.Serializer):
    """用户登录序列化器"""
    username = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        """验证用户登录凭证"""
        user = authenticate(username=attrs['username'], password=attrs['password'])
        if not user:
            raise serializers.ValidationError({"non_field_errors": "Invalid credentials."})

        attrs['user'] = user  # 将用户信息附加到验证的字段中
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""
    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'email', 'avatar', 'bio', 'school_name', 'major', 'role', 'is_staff', 'is_superuser')
        read_only_fields = ('id', 'role', 'is_staff', 'is_superuser')


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, min_length=6)
    
    def validate_old_password(self, value):
        """验证原密码是否正确"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("原密码不正确")
        return value
    
    def validate_new_password(self, value):
        """验证新密码格式"""
        if len(value) < 6:
            raise serializers.ValidationError("新密码长度不能少于6个字符")
        return value
    
    def save(self):
        """保存新密码"""
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user
