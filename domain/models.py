"""
Domain models for Pokémon type data.

The domain model is primarily rule-based (see type_chart.py), so Django models
here are minimal — they exist to persist KC definitions in the database for
foreign key references from other apps.
"""

from django.db import models


class TypeInteraction(models.Model):
    """
    A persisted record of a type→type interaction.

    These are seeded from type_chart.py during migrations/setup and serve
    as the authoritative KC identity that other models reference.
    """

    attacker = models.CharField(max_length=20)
    defender = models.CharField(max_length=20)
    multiplier = models.FloatField(
        help_text="Effectiveness multiplier: 2.0, 0.5, 0.0, or 1.0"
    )
    category = models.CharField(
        max_length=25,
        choices=[
            ("super_effective", "Super Effective"),
            ("not_very_effective", "Not Very Effective"),
            ("no_effect", "No Effect"),
        ],
    )
    intuitiveness = models.CharField(
        max_length=10,
        choices=[
            ("high", "High"),
            ("medium", "Medium"),
            ("low", "Low"),
        ],
        default="medium",
    )

    class Meta:
        unique_together = ("attacker", "defender")
        ordering = ["attacker", "defender"]

    def __str__(self) -> str:
        return f"{self.attacker} → {self.defender} ({self.category})"

    @property
    def kc_id(self) -> str:
        """Unique knowledge component identifier."""
        return f"{self.attacker}_{self.defender}_{self.category}"
