"""
项目级 WebSocket 路由配置

汇总所有 app 的 WebSocket 路由
"""
from channels.routing import URLRouter
from notifications.routing import websocket_urlpatterns as notification_ws_patterns

# 合并所有 WebSocket 路由
websocket_urlpatterns = notification_ws_patterns
