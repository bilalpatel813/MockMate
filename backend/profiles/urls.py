from django.urls import path
from .views import ProfileImageView, ProfileView

urlpatterns = [
    path("me/", ProfileView.as_view(), name="profile-me"),
    path("me/image/", ProfileImageView.as_view(), name="profile-image"),
]
