"""Frontend URL configuration."""

from django.urls import path

from . import views

app_name = "frontend"

urlpatterns = [
    path("", views.index, name="index"),
    path("quiz/", views.quiz, name="quiz"),
    path("progress/", views.progress, name="progress"),
]
