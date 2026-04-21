"""Tutor app URL configuration."""

from django.urls import path

from . import views

app_name = "tutor"

urlpatterns = [
    path("next/", views.next_item, name="next_item"),
    path("submit/", views.submit_answer, name="submit_answer"),
    path("hint/", views.get_hint, name="get_hint"),
    path("progress/", views.progress, name="progress"),
]
