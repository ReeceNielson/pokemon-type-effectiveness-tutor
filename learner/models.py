"""
Learner models — user profiles and per-KC mastery state.

Uses Django's built-in auth User model for learner identity.
"""

from django.conf import settings
from django.db import models

from domain.models import TypeInteraction


class LearnerProfile(models.Model):
    """
    Extension of Django's User model with tutor-specific data.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learner_profile",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    current_category = models.CharField(
        max_length=25,
        choices=[
            ("super_effective", "Super Effective"),
            ("not_very_effective", "Not Very Effective"),
            ("no_effect", "No Effect"),
        ],
        default="super_effective",
        help_text="Which instructional category the learner is currently on.",
    )

    def __str__(self) -> str:
        return f"LearnerProfile({self.user.username})"


class MasteryState(models.Model):
    """
    BKT mastery state for a single KC for a single learner.

    Stores the current probability of knowledge P(L_n) and the BKT
    parameters used for this KC. Parameters may vary per KC based on
    intuitiveness.
    """

    learner = models.ForeignKey(
        LearnerProfile,
        on_delete=models.CASCADE,
        related_name="mastery_states",
    )
    type_interaction = models.ForeignKey(
        TypeInteraction,
        on_delete=models.CASCADE,
        related_name="mastery_states",
    )

    # Current mastery probability P(L_n)
    p_known = models.FloatField(default=0.1)

    # BKT parameters (per-KC, can be tuned by intuitiveness)
    p_init = models.FloatField(default=0.1, help_text="P(L0): initial knowledge")
    p_transit = models.FloatField(default=0.2, help_text="P(T): learning probability")
    p_slip = models.FloatField(default=0.1, help_text="P(S): slip probability")
    p_guess = models.FloatField(default=0.2, help_text="P(G): guess probability")

    # Tracking
    attempts = models.IntegerField(default=0)
    correct_attempts = models.IntegerField(default=0)
    last_attempted = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("learner", "type_interaction")
        ordering = ["p_known"]

    def __str__(self) -> str:
        return (
            f"Mastery({self.learner.user.username}, "
            f"{self.type_interaction}, "
            f"p={self.p_known:.2f})"
        )

    @property
    def is_mastered(self) -> bool:
        """Check if this KC is considered mastered (P(L) >= 0.95)."""
        return self.p_known >= 0.95
