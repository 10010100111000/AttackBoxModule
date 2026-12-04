from django.urls import path
from SocialNetwork import views

urlpatterns = [
    path("", views.index, name="index"),
    path("register", views.register, name="register"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("profile", views.profile, name="profile"),
    path("profile/edit", views.profile_edit, name="profile_edit"),
    path("profile/<int:pk>", views.profile_view, name="profile_view"),
    path("post", views.post_create, name="post_create"),
    path("explore", views.explore, name="explore"),
    path("search", views.search, name="search"),
    path("like/<int:pk>", views.like, name="like"),
    path("likes/<int:pk>", views.likes, name="likes"),
    path("comment/<int:pk>", views.comment, name="comment"),
    path("contacts", views.contacts, name="contacts"),
    path("contacts/request/<int:pk>", views.request_contact, name="request_contact"),
    path("contacts/accept/<int:pk>", views.accept_contact, name="accept_contact"),
    path("messages", views.messages_home, name="messages_home"),
    path("messages/<int:pk>", views.conversation, name="conversation"),
]
