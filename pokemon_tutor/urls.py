"""
URL configuration for pokemon_tutor project.
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from frontend.views import signup

urlpatterns = [
    path("admin/", admin.site.urls),

    # Authentication (Django built-in views)
    path("accounts/login/", auth_views.LoginView.as_view(
        template_name="frontend/login.html",
    ), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/signup/", signup, name="signup"),

    # App URLs
    path("tutor/", include("tutor.urls")),
    path("", include("frontend.urls")),
]
