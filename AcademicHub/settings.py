import mimetypes
import os
import sys
from datetime import timedelta
from pathlib import Path

# 项目路径
BASE_DIR = Path(__file__).resolve().parent.parent

# 检测是否在测试环境
TESTING = 'test' in sys.argv

# 密钥配置，用于加密
SECRET_KEY = "django-insecure-q!dp5!#^!6s*b5mmi43yia*a9fip_gk4bofrl2f%75m+641wd$"

# 调试模式
DEBUG = True

# 域名访问权限
ALLOWED_HOSTS = ["*"]

# App列表
INSTALLED_APPS = [
    'admin_interface',
    'colorfield',
    'daphne',  # Channels ASGI 服务器，必须放在最前面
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

# 如果配置了 Redis，可以使用以下配置：
# CHANNEL_LAYERS = {
#     'default': {
#         'BACKEND': 'channels_redis.core.RedisChannelLayer',
#         'CONFIG': {
#             'hosts': [('127.0.0.1', 6379)],
#         },
#     },
# }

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
    # "AcademicHub.middleware.AntiCrawlerMiddleware",  # 暂时注释掉反爬虫中间件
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
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 8,
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
    'DEFAULT_SCHEMA_CLASS': 'rest_framework.schemas.coreapi.AutoSchema',
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
    # 允许未认证请求通过认证层 (权限层再决定是否允许)
    'UNAUTHENTICATED_USER': None,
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
}

# 允许所有来源（测试时使用，生产环境要更安全）
CORS_ALLOW_ALL_ORIGINS = True

# 允许特定来源（推荐在生产环境使用）
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]

# 允许跨域携带认证信息（如果使用 JWT / Session 认证）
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

# 默认主键类型
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# 自定义用户模型
AUTH_USER_MODEL = "accounts.CustomUser"

# 媒体文件存储根目录
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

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

# 反爬虫配置
CRAWLER_DETECTION = {
    'ENABLED': True,
    'RATE_LIMIT': {
        'ENABLED': True,
        'RATE': '100/hour',  # 每小时最多100次请求
    },
    'USER_AGENT_BLACKLIST': [
        'bot',
        'spider',
        'crawler',
        'scraper',
    ],
    'IP_BLACKLIST': [],  # 可以添加需要封禁的IP
    'REQUEST_TIMEOUT': 30,  # 请求超时时间（秒）
}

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

# 使用Redis作为缓存后端
CACHE_TTL = 60 * 15  # 15分钟
CACHE_MIDDLEWARE_ANONYMOUS_ONLY = True  # 只缓存匿名用户的页面

# 验证码配置
CAPTCHA_LENGTH = 4  # 验证码长度
CAPTCHA_TIMEOUT = 1  # 验证码过期时间（分钟）
CAPTCHA_IMAGE_SIZE = (160, 50)  # 验证码图片大小
CAPTCHA_FONT_SIZE = 28  # 验证码字体大小
CAPTCHA_BACKGROUND_COLOR = '#ffffff'  # 验证码背景颜色
CAPTCHA_FOREGROUND_COLOR = '#001a33'  # 验证码前景颜色
CAPTCHA_NOISE_FUNCTIONS = ('captcha.helpers.noise_dots',)  # 验证码噪点函数
CAPTCHA_CHALLENGE_FUNCT = 'captcha.helpers.math_challenge'  # 使用数学运算作为验证码
CAPTCHA_FONT_PATH = None  # 使用默认字体
CAPTCHA_LETTER_ROTATION = (-35, 35)  # 字母旋转角度范围
CAPTCHA_NOISE_DOTS = 3  # 噪点数量
CAPTCHA_NOISE_LINES = 1  # 噪线数量
CAPTCHA_FLITE_PATH = None  # 不使用语音验证码

# CORS 配置
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
CORS_ALLOWED_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]
CORS_ALLOWED_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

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
            'propagate': True,
        },
        'comments': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
}
