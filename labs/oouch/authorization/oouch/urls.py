from django.conf.urls import include, url
from django.contrib import admin
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    url(r"^$", views.home, name="home"),
    url(r"^register/$", views.register, name="register"),
    url(r"^login/$", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    url(r"^logout/$", auth_views.LogoutView.as_view(next_page="/"), name="logout"),
    url(r"^profile/$", views.profile, name="profile"),
    url(r"^admin/", admin.site.urls),
    url(r"^oauth/authorize/$", views.OouchAuthorizationView.as_view(), name="authorize"),
    url(r"^oauth/applications/register/$", views.DeveloperApplicationRegistration.as_view(), name="application_register"),
    url(r"^oauth/applications/$", views.AdministratorApplicationList.as_view(), name="application_list"),
    url(r"^oauth/", include("oauth2_provider.urls", namespace="oauth2_provider")),
    url(r"^api/get_user/$", views.get_user, name="get_user"),
    url(r"^api/get_ssh/$", views.get_ssh, name="get_ssh"),
]
