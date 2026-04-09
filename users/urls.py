from django.urls import path
from .views import RegisterView, LoginView, ProfileView, ProfileDetailView, MatchUserView
from .views import SendMessageView, ChatHistoryView

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('profile/', ProfileView.as_view()),
    path('profile/update/', ProfileDetailView.as_view()),
    path('match/', MatchUserView.as_view()),

    path('send-message/', SendMessageView.as_view()),  # 👈 NEW
    path('chat/<int:user_id>/', ChatHistoryView.as_view()),  # 👈 NEW
]