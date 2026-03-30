from django.urls import path
from .views import RegisterView, ProfileView, PostListCreateView

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('profile/', ProfileView.as_view()),
    path('posts/', PostListCreateView.as_view()),
]