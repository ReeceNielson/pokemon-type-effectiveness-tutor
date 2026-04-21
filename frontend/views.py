"""
Frontend views — render the learner-facing pages.
"""

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def index(request):
    """Landing page."""
    return render(request, "frontend/index.html")


def signup(request):
    """User registration page."""
    if request.user.is_authenticated:
        return redirect("frontend:quiz")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("frontend:quiz")
    else:
        form = UserCreationForm()

    return render(request, "frontend/signup.html", {"form": form})


@login_required
def quiz(request):
    """Main quiz interface."""
    return render(request, "frontend/quiz.html")


@login_required
def progress(request):
    """Mastery progress dashboard."""
    return render(request, "frontend/progress.html")
