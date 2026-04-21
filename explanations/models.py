"""
Explanation models — cached LLM-generated explanations.
"""

from django.db import models

from domain.models import TypeInteraction


class CachedExplanation(models.Model):
    """
    A cached LLM-generated explanation for a type interaction.

    Explanations are expensive (API calls), so we cache them in the DB
    and reuse them across learners.
    """

    type_interaction = models.OneToOneField(
        TypeInteraction,
        on_delete=models.CASCADE,
        related_name="explanation",
    )
    text = models.TextField(help_text="The LLM-generated explanation text.")
    created_at = models.DateTimeField(auto_now_add=True)
    model_used = models.CharField(
        max_length=50,
        default="gpt-4o-mini",
        help_text="The OpenAI model that generated this explanation.",
    )

    def __str__(self) -> str:
        return f"Explanation({self.type_interaction})"
