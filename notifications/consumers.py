"""
WebSocket Consumer 用于实时通知推送

Requirements: 12.2 - 有新通知产生时通过 WebSocket 实时推送到用户客户端
"""
import json
from urllib.parse import parse_qs
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth import get_user_model

CustomUser = get_user_model()


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    通知 WebSocket Consumer
    
    处理用户的 WebSocket 连接，用于实时推送通知
    每个用户有一个独立的通知频道：notification_user_{user_id}
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = None
        self.user_group_name = None
    
    async def connect(self):
        """
        处理 WebSocket 连接请求
        
        从 URL 查询参数中获取 JWT Token 进行认证
        认证成功后将用户加入其专属通知频道
        """
        # 从查询参数获取 token
        query_string = self.scope.get('query_string', b'').decode()
        query_params = parse_qs(query_string)
        token = query_params.get('token', [None])[0]
        
        if not token:
            # 没有 token，拒绝连接
            await self.close(code=4001)
            return
        
        # 验证 token 并获取用户
        user = await self.get_user_from_token(token)
        if not user:
            # token 无效，拒绝连接
            await self.close(code=4002)
            return
        
        # 保存用户信息
        self.user = user
        self.user_group_name = f'notification_user_{user.id}'
        
        # 将用户加入其专属通知频道
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        # 接受连接
        await self.accept()
        
        # 发送连接成功消息
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': '连接成功',
            'user_id': user.id
        }))
    
    async def disconnect(self, code):
        """
        处理 WebSocket 断开连接
        
        将用户从其通知频道中移除
        
        Args:
            code: WebSocket 关闭代码
        """
        _ = code  # 忽略未使用的参数
        if self.user_group_name:
            await self.channel_layer.group_discard(
                self.user_group_name,
                self.channel_name
            )
    
    async def receive(self, text_data=None, bytes_data=None):
        """
        处理从客户端接收的消息
        
        目前主要用于心跳检测
        
        Args:
            text_data: 文本消息数据
            bytes_data: 二进制消息数据（未使用）
        """
        _ = bytes_data  # 忽略未使用的参数
        if not text_data:
            return
            
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'ping':
                # 心跳响应
                await self.send(text_data=json.dumps({
                    'type': 'pong'
                }))
            elif message_type == 'mark_read':
                # 标记通知已读（可选功能）
                notification_id = data.get('notification_id')
                if notification_id:
                    await self.mark_notification_read(notification_id)
        except json.JSONDecodeError:
            pass
    
    async def notification_message(self, event):
        """
        处理通知消息事件
        
        当有新通知时，通过 channel_layer 发送到此方法
        然后推送给客户端
        """
        # 发送通知给 WebSocket 客户端
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification': event['notification']
        }))
    
    @database_sync_to_async
    def get_user_from_token(self, token):
        """
        从 JWT Token 获取用户
        
        Args:
            token: JWT Access Token 字符串
            
        Returns:
            CustomUser 实例或 None
        """
        try:
            # 验证 token
            access_token = AccessToken(token)
            user_id = access_token['user_id']
            
            # 获取用户
            user = CustomUser.objects.get(id=user_id)
            return user
        except TokenError as e:
            return None
        except CustomUser.DoesNotExist:
            return None
        except Exception as e:
            return None
    
    @database_sync_to_async
    def mark_notification_read(self, notification_id):
        """
        标记通知为已读
        
        Args:
            notification_id: 通知 ID
        """
        # 延迟导入避免循环导入
        from notifications.models import Notification
        
        Notification.objects.filter(
            id=notification_id,
            user=self.user
        ).update(is_read=True)
