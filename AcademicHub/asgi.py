"""
ASGI config for AcademicHub project.

配置 Django Channels 支持 HTTP 和 WebSocket 协议

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AcademicHub.settings')

# 必须在导入其他模块之前初始化 Django
django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from AcademicHub.routing import websocket_urlpatterns


application = ProtocolTypeRouter({
    # HTTP 请求使用 Django ASGI 应用处理
    "http": django_asgi_app,
    
    # WebSocket 请求使用 Channels 路由处理
    "websocket": AllowedHostsOriginValidator(
        URLRouter(websocket_urlpatterns)
    ),
})
