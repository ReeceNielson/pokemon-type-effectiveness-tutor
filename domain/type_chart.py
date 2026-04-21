"""
Pokémon type effectiveness chart.

Contains all 18 types and the complete effectiveness matrix.
Multipliers: 2.0 = super effective, 0.5 = not very effective, 0.0 = no effect, 1.0 = normal.
"""

from enum import Enum


class PokemonType(Enum):
    """All 18 Pokémon types."""
    NORMAL = "Normal"
    FIRE = "Fire"
    WATER = "Water"
    ELECTRIC = "Electric"
    GRASS = "Grass"
    ICE = "Ice"
    FIGHTING = "Fighting"
    POISON = "Poison"
    GROUND = "Ground"
    FLYING = "Flying"
    PSYCHIC = "Psychic"
    BUG = "Bug"
    ROCK = "Rock"
    GHOST = "Ghost"
    DRAGON = "Dragon"
    DARK = "Dark"
    STEEL = "Steel"
    FAIRY = "Fairy"


# fmt: off
# Effectiveness matrix: TYPE_CHART[attacker][defender] = multiplier
# Only non-1.0 entries are stored; missing entries default to 1.0.
_SUPER_EFFECTIVE = {
    PokemonType.NORMAL: [],
    PokemonType.FIRE: [PokemonType.GRASS, PokemonType.ICE, PokemonType.BUG, PokemonType.STEEL],
    PokemonType.WATER: [PokemonType.FIRE, PokemonType.GROUND, PokemonType.ROCK],
    PokemonType.ELECTRIC: [PokemonType.WATER, PokemonType.FLYING],
    PokemonType.GRASS: [PokemonType.WATER, PokemonType.GROUND, PokemonType.ROCK],
    PokemonType.ICE: [PokemonType.GRASS, PokemonType.GROUND, PokemonType.FLYING, PokemonType.DRAGON],
    PokemonType.FIGHTING: [PokemonType.NORMAL, PokemonType.ICE, PokemonType.ROCK, PokemonType.DARK, PokemonType.STEEL],
    PokemonType.POISON: [PokemonType.GRASS, PokemonType.FAIRY],
    PokemonType.GROUND: [PokemonType.FIRE, PokemonType.ELECTRIC, PokemonType.POISON, PokemonType.ROCK, PokemonType.STEEL],
    PokemonType.FLYING: [PokemonType.GRASS, PokemonType.FIGHTING, PokemonType.BUG],
    PokemonType.PSYCHIC: [PokemonType.FIGHTING, PokemonType.POISON],
    PokemonType.BUG: [PokemonType.GRASS, PokemonType.PSYCHIC, PokemonType.DARK],
    PokemonType.ROCK: [PokemonType.FIRE, PokemonType.ICE, PokemonType.FLYING, PokemonType.BUG],
    PokemonType.GHOST: [PokemonType.GHOST, PokemonType.PSYCHIC],
    PokemonType.DRAGON: [PokemonType.DRAGON],
    PokemonType.DARK: [PokemonType.PSYCHIC, PokemonType.GHOST],
    PokemonType.STEEL: [PokemonType.ICE, PokemonType.ROCK, PokemonType.FAIRY],
    PokemonType.FAIRY: [PokemonType.FIGHTING, PokemonType.DRAGON, PokemonType.DARK],
}

_NOT_VERY_EFFECTIVE = {
    PokemonType.NORMAL: [PokemonType.ROCK, PokemonType.STEEL],
    PokemonType.FIRE: [PokemonType.FIRE, PokemonType.WATER, PokemonType.ROCK, PokemonType.DRAGON],
    PokemonType.WATER: [PokemonType.WATER, PokemonType.GRASS, PokemonType.DRAGON],
    PokemonType.ELECTRIC: [PokemonType.ELECTRIC, PokemonType.GRASS, PokemonType.DRAGON],
    PokemonType.GRASS: [PokemonType.FIRE, PokemonType.GRASS, PokemonType.POISON, PokemonType.FLYING, PokemonType.BUG, PokemonType.DRAGON, PokemonType.STEEL],
    PokemonType.ICE: [PokemonType.FIRE, PokemonType.WATER, PokemonType.ICE, PokemonType.STEEL],
    PokemonType.FIGHTING: [PokemonType.POISON, PokemonType.FLYING, PokemonType.PSYCHIC, PokemonType.BUG, PokemonType.FAIRY],
    PokemonType.POISON: [PokemonType.POISON, PokemonType.GROUND, PokemonType.ROCK, PokemonType.GHOST],
    PokemonType.GROUND: [PokemonType.GRASS, PokemonType.BUG],
    PokemonType.FLYING: [PokemonType.ELECTRIC, PokemonType.ROCK, PokemonType.STEEL],
    PokemonType.PSYCHIC: [PokemonType.PSYCHIC, PokemonType.STEEL],
    PokemonType.BUG: [PokemonType.FIRE, PokemonType.FIGHTING, PokemonType.POISON, PokemonType.FLYING, PokemonType.GHOST, PokemonType.STEEL, PokemonType.FAIRY],
    PokemonType.ROCK: [PokemonType.FIGHTING, PokemonType.GROUND, PokemonType.STEEL],
    PokemonType.GHOST: [PokemonType.DARK],
    PokemonType.DRAGON: [PokemonType.STEEL],
    PokemonType.DARK: [PokemonType.FIGHTING, PokemonType.DARK, PokemonType.FAIRY],
    PokemonType.STEEL: [PokemonType.FIRE, PokemonType.WATER, PokemonType.ELECTRIC, PokemonType.STEEL],
    PokemonType.FAIRY: [PokemonType.FIRE, PokemonType.POISON, PokemonType.STEEL],
}

_NO_EFFECT = {
    PokemonType.NORMAL: [PokemonType.GHOST],
    PokemonType.FIRE: [],
    PokemonType.WATER: [],
    PokemonType.ELECTRIC: [PokemonType.GROUND],
    PokemonType.GRASS: [],
    PokemonType.ICE: [],
    PokemonType.FIGHTING: [PokemonType.GHOST],
    PokemonType.POISON: [PokemonType.STEEL],
    PokemonType.GROUND: [PokemonType.FLYING],
    PokemonType.FLYING: [],
    PokemonType.PSYCHIC: [PokemonType.DARK],
    PokemonType.BUG: [],
    PokemonType.ROCK: [],
    PokemonType.GHOST: [PokemonType.NORMAL],
    PokemonType.DRAGON: [PokemonType.FAIRY],
    PokemonType.DARK: [],
    PokemonType.STEEL: [],
    PokemonType.FAIRY: [],
}
# fmt: on


def get_effectiveness(attacker: PokemonType, defender: PokemonType) -> float:
    """
    Return the type effectiveness multiplier for attacker → defender.

    Returns:
        2.0  — super effective
        0.5  — not very effective
        0.0  — no effect (immunity)
        1.0  — normal effectiveness
    """
    if defender in _SUPER_EFFECTIVE.get(attacker, []):
        return 2.0
    if defender in _NOT_VERY_EFFECTIVE.get(attacker, []):
        return 0.5
    if defender in _NO_EFFECT.get(attacker, []):
        return 0.0
    return 1.0


def get_all_types() -> list[PokemonType]:
    """Return a list of all 18 Pokémon types."""
    return list(PokemonType)
