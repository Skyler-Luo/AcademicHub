from asgiref.sync import sync_to_async
from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from AcademicHub.asgi import application
from notifications.utils import create_and_push_notification, bulk_create_and_push_notifications


class RealDelivery(TransactionTestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='receiver')
        self.other = get_user_model().objects.create_user(username='other')

    async def test_password_change_stops_delivery_and_reconnect(self):
        token = RefreshToken.for_user(self.user).access_token
        url = f'/ws/?token={token}'
        headers = [(b'origin', b'http://localhost:8080')]
        socket = WebsocketCommunicator(application, url, headers=headers)
        self.assertTrue((await socket.connect())[0])
        try:
            await socket.receive_json_from()
            self.user.set_password('New-test-password-47')
            await self.user.asave(update_fields=['password'])
            await sync_to_async(create_and_push_notification)(self.user, 'new session only', 'system')
            self.assertEqual(await socket.receive_output(), {'type': 'websocket.close', 'code': 4002})
        finally:
            await socket.disconnect()
        other = WebsocketCommunicator(application, url, headers=headers)
        try:
            self.assertEqual(await other.connect(), (False, 4002))
        finally:
            await other.disconnect()

    async def test_committed_delivery(self):
        token = RefreshToken.for_user(self.user).access_token
        socket = WebsocketCommunicator(application, f'/ws/?token={token}', headers=[(b'origin', b'http://localhost:8080')])
        self.assertTrue((await socket.connect())[0])
        try:
            self.assertEqual((await socket.receive_json_from())['user_id'], self.user.pk)
            first = await sync_to_async(create_and_push_notification)(self.user, 'one', 'system')
            batch = await sync_to_async(bulk_create_and_push_notifications)([
                dict(user=self.other, content='other', notification_type='system'),
                dict(user=self.user, content='two', notification_type='announcement')
            ])
            for row in (first, batch[1]):
                payload = await socket.receive_json_from()
                self.assertEqual(payload['type'], 'notification')
                self.assertEqual(payload['notification']['id'], row.pk)
                self.assertEqual(payload['notification']['content'], row.content)
            self.assertTrue(await socket.receive_nothing(timeout=0.2))
        finally:
            await socket.disconnect()
