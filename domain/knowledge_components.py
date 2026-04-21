"""
Knowledge Components (KCs) for the Pokémon type tutor.

Each KC represents a single type→type interaction that learners need to master.
KCs are categorized by effectiveness type and intuitiveness.
"""

from dataclasses import dataclass
from enum import Enum

from .type_chart import PokemonType, get_effectiveness, get_all_types


class EffectivenessCategory(Enum):
    """Categories of type effectiveness."""
    SUPER_EFFECTIVE = "super_effective"
    NOT_VERY_EFFECTIVE = "not_very_effective"
    NO_EFFECT = "no_effect"


class Intuitiveness(Enum):
    """How intuitive a KC is for new learners. Affects initial P(L0)."""
    HIGH = "high"      # e.g., Water > Fire — most people guess correctly
    MEDIUM = "medium"  # e.g., Rock > Fire — somewhat intuitive
    LOW = "low"        # e.g., Psychic > Poison — not obvious at all


@dataclass(frozen=True)
class KnowledgeComponent:
    """A single testable fact about type effectiveness."""
    attacker: PokemonType
    defender: PokemonType
    category: EffectivenessCategory
    intuitiveness: Intuitiveness = Intuitiveness.MEDIUM

    @property
    def kc_id(self) -> str:
        """Unique identifier for this KC."""
        return f"{self.attacker.name}_{self.defender.name}_{self.category.value}"

    @property
    def multiplier(self) -> float:
        """The effectiveness multiplier for this interaction."""
        return get_effectiveness(self.attacker, self.defender)

    def __str__(self) -> str:
        labels = {
            EffectivenessCategory.SUPER_EFFECTIVE: "super effective against",
            EffectivenessCategory.NOT_VERY_EFFECTIVE: "not very effective against",
            EffectivenessCategory.NO_EFFECT: "has no effect on",
        }
        return f"{self.attacker.value} {labels[self.category]} {self.defender.value}"


# ── Intuitiveness overrides ─────────────────────────────────────────
# These relationships are generally considered intuitive by learners.
_HIGH_INTUITIVENESS = {
    (PokemonType.WATER, PokemonType.FIRE),
    (PokemonType.FIRE, PokemonType.GRASS),
    (PokemonType.GRASS, PokemonType.WATER),
    (PokemonType.ELECTRIC, PokemonType.WATER),
    (PokemonType.FIRE, PokemonType.ICE),
    (PokemonType.WATER, PokemonType.ROCK),
    (PokemonType.WATER, PokemonType.GROUND),
    (PokemonType.GROUND, PokemonType.ELECTRIC),
    (PokemonType.GROUND, PokemonType.FIRE),
    (PokemonType.ROCK, PokemonType.FIRE),
    (PokemonType.ICE, PokemonType.GRASS),
    (PokemonType.ICE, PokemonType.GROUND),
    (PokemonType.FIGHTING, PokemonType.NORMAL),
    (PokemonType.NORMAL, PokemonType.GHOST),    # immunity
    (PokemonType.GHOST, PokemonType.NORMAL),     # immunity
    (PokemonType.ELECTRIC, PokemonType.GROUND),  # immunity
    (PokemonType.GROUND, PokemonType.FLYING),    # immunity
}

# These relationships are considered non-obvious.
_LOW_INTUITIVENESS = {
    (PokemonType.PSYCHIC, PokemonType.POISON),
    (PokemonType.BUG, PokemonType.PSYCHIC),
    (PokemonType.BUG, PokemonType.DARK),
    (PokemonType.POISON, PokemonType.FAIRY),
    (PokemonType.FAIRY, PokemonType.DRAGON),
    (PokemonType.DRAGON, PokemonType.FAIRY),     # immunity
    (PokemonType.STEEL, PokemonType.FAIRY),
    (PokemonType.DARK, PokemonType.PSYCHIC),
    (PokemonType.PSYCHIC, PokemonType.DARK),     # immunity
    (PokemonType.GHOST, PokemonType.PSYCHIC),
    (PokemonType.FIGHTING, PokemonType.GHOST),   # immunity
}


def _get_intuitiveness(attacker: PokemonType, defender: PokemonType) -> Intuitiveness:
    """Determine the intuitiveness of a type interaction."""
    pair = (attacker, defender)
    if pair in _HIGH_INTUITIVENESS:
        return Intuitiveness.HIGH
    if pair in _LOW_INTUITIVENESS:
        return Intuitiveness.LOW
    return Intuitiveness.MEDIUM


def _multiplier_to_category(multiplier: float) -> EffectivenessCategory | None:
    """Convert a multiplier value to its effectiveness category, or None for normal."""
    if multiplier == 2.0:
        return EffectivenessCategory.SUPER_EFFECTIVE
    if multiplier == 0.5:
        return EffectivenessCategory.NOT_VERY_EFFECTIVE
    if multiplier == 0.0:
        return EffectivenessCategory.NO_EFFECT
    return None  # 1.0 = normal, not a KC


def generate_all_kcs() -> list[KnowledgeComponent]:
    """
    Generate the full list of Knowledge Components from the type chart.

    Only non-normal (1.0×) interactions become KCs — learners don't need
    to memorize that Normal is neutral against Water.
    """
    kcs: list[KnowledgeComponent] = []
    for attacker in get_all_types():
        for defender in get_all_types():
            multiplier = get_effectiveness(attacker, defender)
            category = _multiplier_to_category(multiplier)
            if category is not None:
                kcs.append(KnowledgeComponent(
                    attacker=attacker,
                    defender=defender,
                    category=category,
                    intuitiveness=_get_intuitiveness(attacker, defender),
                ))
    return kcs


def get_kcs_by_category(category: EffectivenessCategory) -> list[KnowledgeComponent]:
    """Return all KCs of a given category (e.g., all super-effective relationships)."""
    return [kc for kc in generate_all_kcs() if kc.category == category]
