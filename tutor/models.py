"""
Tutor models — practice sessions and attempt records.
"""

from django.db import models

from domain.models import TypeInteraction
from learner.models import LearnerProfile


class PracticeSession(models.Model):
    """
    A learning session — groups a sequence of practice attempts.
    """

    learner = models.ForeignKey(
        LearnerProfile,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self) -> str:
        return f"Session({self.learner.user.username}, {self.started_at:%Y-%m-%d %H:%M})"


class PracticeAttempt(models.Model):
    """
    A single question-answer attempt within a practice session.
    """

    ITEM_TYPE_CHOICES = [
        ("multiple_choice", "Multiple Choice"),
        ("classification", "Classification"),
        ("reverse", "Reverse Question"),
    ]

    session = models.ForeignKey(
        PracticeSession,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    type_interaction = models.ForeignKey(
        TypeInteraction,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES)
    question_text = models.TextField()
    learner_answer = models.CharField(max_length=100)
    correct_answer = models.CharField(max_length=100)
    is_correct = models.BooleanField()
    hint_used = models.BooleanField(default=False)
    hint_level = models.IntegerField(
        default=0,
        help_text="0=none, 1=light cue, 2=LLM mnemonic, 3=explicit rule",
    )
    responded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-responded_at"]

    def __str__(self) -> str:
        status = "✓" if self.is_correct else "✗"
        return f"Attempt({status} {self.type_interaction})"
