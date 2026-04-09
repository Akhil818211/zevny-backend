from rest_framework import generics
from django.contrib.auth.models import User
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Profile, Message
from .serializers import RegisterSerializer, ProfileSerializer, MessageSerializer

import random


# ✅ Register
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


# ✅ Login
class LoginView(TokenObtainPairView):
    pass


# ✅ Simple Profile Check
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "message": f"Hello {request.user.username}, welcome to Zenvy 🎉"
        })


# ✅ Get & Update Profile
class ProfileDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile = request.user.profile
        serializer = ProfileSerializer(profile, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors)


# ✅ Match User
class MatchUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        my_profile = request.user.profile

        if not my_profile.gender:
            return Response({"error": "Please set your gender first"})

        target_gender = 'female' if my_profile.gender == 'male' else 'male'

        users = Profile.objects.filter(
            gender=target_gender,
            is_online=True
        ).exclude(user=request.user)

        if not users.exists():
            return Response({"message": "No users available 😢"})

        random_user = random.choice(users)
        serializer = ProfileSerializer(random_user)

        return Response(serializer.data)


# ✅ Send Message
class SendMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        receiver_id = request.data.get('receiver')
        text = request.data.get('text')

        if not receiver_id or not text:
            return Response({"error": "receiver and text required"})

        try:
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            return Response({"error": "User not found"})

        message = Message.objects.create(
            sender=request.user,
            receiver=receiver,
            text=text
        )

        return Response({
            "message": "Message sent ✅"
        })


# ✅ Chat History
class ChatHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        messages = Message.objects.filter(
            sender__in=[request.user.id, user_id],
            receiver__in=[request.user.id, user_id]
        ).order_by('timestamp')

        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)