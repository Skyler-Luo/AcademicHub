"""
WebSocket 路由配置

定义 WebSocket URL 路由，将 /ws/notifications/ 映射到 NotificationConsumer
"""
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/notifications/$', consumers.NotificationConsumer.as_asgi()),
    # 兼容客户端直接连接 /ws 的旧路径
    re_path(r'ws/?$', consumers.NotificationConsumer.as_asgi()),
]

