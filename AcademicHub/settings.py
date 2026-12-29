import mimetypes
import os
import sys
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

# 项目路径
BASE_DIR = Path(__file__).resolve().parent.parent

# 检测是否在测试环境
TESTING = 'test' in sys.argv

DEBUG = os.getenv('DJANGO_DEBUG', 'true').lower() in ('1', 'true', 'yes')


def env_list(name, default=''):
    return [part.strip() for part in os.getenv(name, default).split(',') if part.strip()]


def get_secret_key():
    key = os.getenv('DJANGO_SECRET_KEY')
    if key:
        return key
    if TESTING:
        return get_random_secret_key()
    if not DEBUG:
        raise ImproperlyConfigured('生产环境必须设置 DJANGO_SECRET_KEY')

    # 本机开发使用独立密钥，重启后已有会话仍可使用。
    path = BASE_DIR / '.django-dev-key'
    if not path.exists():
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd, 'w', encoding='ascii') as stream:
                stream.write(get_random_secret_key())
    return path.read_text(encoding='ascii').strip()


SECRET_KEY = get_secret_key()
ALLOWED_HOSTS = env_list('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,[::1]' if DEBUG else '')
if not ALLOWED_HOSTS and not TESTING:
    raise ImproperlyConfigured('请设置 DJANGO_ALLOWED_HOSTS')

# 仅在确认外层代理和证书已配置后启用应用层 HTTPS 跳转及 HSTS。
if not DEBUG and not TESTING:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = os.getenv('DJANGO_SECURE_SSL_REDIRECT', 'false').lower() in ('1', 'true', 'yes')
    SECURE_HSTS_SECONDS = int(os.getenv('DJANGO_SECURE_HSTS_SECONDS', '0'))

# App列表
INSTALLED_APPS = [
    'admin_interface',
    'colorfield',
    'daphne',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'channels',  # Django Channels
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'markdownx',
    'mdeditor',
    'accounts',
    'documents',
    'comments',
    'notifications',
    'articles',
    'calendar_events.apps.CalendarEventsConfig',
    'search',
    'public_content',
]

# ASGI 应用配置
ASGI_APPLICATION = 'AcademicHub.asgi.application'

# Channels 配置
# 开发环境使用内存 Channel Layer
# 生产环境应使用 Redis Channel Layer
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer'
    }
}

# 中间件列表
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.http.ConditionalGetMiddleware",
]

INTERNAL_IPS = ['127.0.0.1']

# 路由配置
ROOT_URLCONF = "AcademicHub.urls"

# 模板配置
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / 'templates']
        ,
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# WSGI配置
WSGI_APPLICATION = "AcademicHub.wsgi.application"

# 数据库配置
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# 密码验证器
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {
            "min_length": 8
        }
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# 配置 REST framework
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'AcademicHub.pagination.StandardPagination',
    'PAGE_SIZE': 8,
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
    'DEFAULT_SCHEMA_CLASS': 'rest_framework.schemas.coreapi.AutoSchema',
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
}

# 在非测试环境下启用速率限制
if not TESTING:
    REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ]
    REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {
        'anon': '1000/hour',
        'user': '1000/hour'
    }

# 配置 JWT
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=14),
    'CHECK_REVOKE_TOKEN': True,
    'TOKEN_REFRESH_SERIALIZER': 'accounts.serializers.SessionRefreshSerializer',
}

# 未配置邮件服务时保留站内提醒，找回密码页会提示向管理员求助。
FRONTEND_URL = os.getenv('DJANGO_FRONTEND_URL', 'http://localhost:8080' if DEBUG else '').rstrip('/')
EMAIL_HOST = os.getenv('DJANGO_EMAIL_HOST', '')
EMAIL_BACKEND = ('django.core.mail.backends.smtp.EmailBackend' if EMAIL_HOST
                 else 'django.core.mail.backends.dummy.EmailBackend')
EMAIL_PORT = int(os.getenv('DJANGO_EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('DJANGO_EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('DJANGO_EMAIL_HOST_PASSWORD', '')
EMAIL_USE_SSL = os.getenv('DJANGO_EMAIL_USE_SSL', 'false').lower() in ('1', 'true', 'yes')
EMAIL_USE_TLS = not EMAIL_USE_SSL and os.getenv('DJANGO_EMAIL_USE_TLS', 'true').lower() in ('1', 'true', 'yes')
EMAIL_TIMEOUT = 8
DEFAULT_FROM_EMAIL = os.getenv('DJANGO_DEFAULT_FROM_EMAIL', EMAIL_HOST_USER or 'noreply@localhost')
PASSWORD_RESET_TIMEOUT = 3600

CORS_ALLOWED_ORIGINS = env_list(
    'DJANGO_CORS_ALLOWED_ORIGINS',
    'http://localhost:5173,http://127.0.0.1:5173,http://localhost:8080,http://127.0.0.1:8080'
    if DEBUG else '',
)
CORS_ALLOW_CREDENTIALS = True

# 语言配置
LANGUAGE_CODE = "zh-Hans"

# 时区配置
TIME_ZONE = "Asia/Shanghai"
CALENDAR_EVENT_REMINDER_MINUTES = 30

# 国际化配置
USE_I18N = True

# 本地化配置
USE_TZ = True

# 静态资源路径
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# 默认主键类型
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# 自定义用户模型
AUTH_USER_MODEL = "accounts.CustomUser"

# 媒体文件存储根目录
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
if TESTING:
    from tempfile import TemporaryDirectory

    _test_media = TemporaryDirectory(prefix='academichub-tests-')
    MEDIA_ROOT = _test_media.name

# 媒体文件的 URL 前缀
MEDIA_URL = '/media/'

# 静态文件存储根目录
STATICFILES_DIRS = [
    BASE_DIR / "static",
]

# 设置最大上传文件大小（单位为字节）
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10MB

# 启用 Pygments 高亮
MARKDOWNX_USE_PYGMENTS = True
MARKDOWNX_MARKDOWN_EXTENSIONS = ['extra', 'codehilite', 'fenced_code']
MARKDOWNX_PYGMENTS_STYLE = 'default'  # 选择代码高亮主题

# HTTP 响应头
X_FRAME_OPTIONS = "SAMEORIGIN"

# 禁用系统检查
SILENCED_SYSTEM_CHECKS = ["security.W019"]

# 处理 JavaScript 文件时使用正确的 MIME 类型
mimetypes.add_type("application/javascript", ".js")

# 缓存配置
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# 使用缓存作为会话后端
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"

MDEDITOR_CONFIGS = {
    "default": {
        "width": "100%",
        "height": 500,
        "toolbar": [
            "undo", "redo", "|",
            "bold", "del", "italic", "quote", "ucwords", "uppercase", "lowercase", "|",
            "h1", "h2", "h3", "h4", "h5", "h6", "|",
            "list-ul", "list-ol", "hr", "|",
            "link", "reference-link", "image", "code", "code-block", "table", "datetime", "|",
            "watch", "preview", "fullscreen"
        ],
        "upload_image_formats": ["jpg", "jpeg", "gif", "png", "bmp", "webp"],
        "image_folder": "mdeditor",
        "theme": "default",
        "preview_theme": "default",
        "editor_theme": "default",
        "code_theme": "default",
    }
}

# 添加或更新日志配置
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'debug.log'),
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'comments': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}
