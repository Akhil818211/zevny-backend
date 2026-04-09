import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Message


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.user = self.scope["user"]
        self.other_user_id = self.scope['url_route']['kwargs']['user_id']

        # ❌ block unauthenticated users
        if self.user.is_anonymous:
            await self.close()
            return

        # ✅ create unique room (user1-user2)
        ids = sorted([self.user.id, int(self.other_user_id)])
        self.room_name = f"chat_{ids[0]}_{ids[1]}"

        await self.channel_layer.group_add(
            self.room_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_name,
            self.channel_name
        )

    # 🔥 MAIN RECEIVE (CHAT + VIDEO SIGNAL)
    async def receive(self, text_data):
        data = json.loads(text_data)

        # 💬 CHAT MESSAGE
        if "message" in data:
            message_text = data["message"]

            # save message
            await self.save_message(
                self.user.id,
                self.other_user_id,
                message_text
            )

            await self.channel_layer.group_send(
                self.room_name,
                {
                    "type": "chat_message",
                    "message": message_text,
                    "sender": self.user.username
                }
            )

        # 🎥 VIDEO SIGNALING (WebRTC)
        if "signal" in data:
            await self.channel_layer.group_send(
                self.room_name,
                {
                    "type": "signal_message",
                    "signal": data["signal"],
                    "sender": self.user.username
                }
            )

    # 💬 SEND CHAT TO FRONTEND
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "message": event["message"],
            "sender": event["sender"]
        }))

    # 🎥 SEND SIGNAL TO FRONTEND
    async def signal_message(self, event):
        await self.send(text_data=json.dumps({
            "signal": event["signal"],
            "sender": event["sender"]
        }))

    # 💾 SAVE MESSAGE TO DATABASE
    @database_sync_to_async
    def save_message(self, sender_id, receiver_id, text):
        sender = User.objects.get(id=sender_id)
        receiver = User.objects.get(id=receiver_id)

        Message.objects.create(
            sender=sender,
            receiver=receiver,
            text=text
        )