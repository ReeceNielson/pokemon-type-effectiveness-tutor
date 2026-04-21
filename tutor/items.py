"""
Item generation — creates practice questions from KCs.

Supports multiple choice, classification, and reverse question formats.
"""

import random
from dataclasses import dataclass

from domain.models import TypeInteraction
from domain.type_chart import PokemonType, get_all_types, get_effectiveness


@dataclass
class PracticeItem:
    """A generated practice question."""
    type_interaction: TypeInteraction
    item_type: str             # "multiple_choice", "classification", "reverse"
    question_text: str
    correct_answer: str
    choices: list[str]         # All answer options (including correct)


def generate_item(
    interaction: TypeInteraction,
    item_type: str | None = None,
) -> PracticeItem:
    """
    Generate a practice item for a given type interaction.

    Args:
        interaction: The TypeInteraction (KC) to generate a question for.
        item_type: Force a specific item type, or None to pick randomly.

    Returns:
        A PracticeItem with question, answer, and distractors.
    """
    if item_type is None:
        item_type = random.choice(["multiple_choice", "classification", "reverse"])

    generators = {
        "multiple_choice": _generate_multiple_choice,
        "classification": _generate_classification,
        "reverse": _generate_reverse,
    }

    generator = generators.get(item_type, _generate_multiple_choice)
    return generator(interaction)


def _generate_multiple_choice(interaction: TypeInteraction) -> PracticeItem:
    """
    'What is [attacker] super effective against?'
    Choices: correct defender + 3 random distractors.
    """
    attacker_val = interaction.attacker
    defender_val = interaction.defender
    category_label = _category_display(interaction.category)

    attacker_enum = PokemonType(attacker_val)
    defender_enum = PokemonType(defender_val)
    target_effectiveness = get_effectiveness(attacker_enum, defender_enum)

    question = f"What type is {attacker_val} {category_label}?"

    # Generate distractors: types that DO NOT have the same effectiveness
    all_types = get_all_types()
    distractors = [
        t.value for t in all_types
        if get_effectiveness(attacker_enum, t) != target_effectiveness
    ]
    random.shuffle(distractors)
    distractors = distractors[:3]

    choices = distractors + [defender_val]
    random.shuffle(choices)

    return PracticeItem(
        type_interaction=interaction,
        item_type="multiple_choice",
        question_text=question,
        correct_answer=defender_val,
        choices=choices,
    )


def _generate_classification(interaction: TypeInteraction) -> PracticeItem:
    """
    'What is the effectiveness of [attacker] against [defender]?'
    Choices: super effective, not very effective, no effect.
    """
    attacker = interaction.attacker
    defender = interaction.defender

    question = f"What is the effectiveness of {attacker} against {defender}?"
    correct = _category_display(interaction.category)

    choices = ["super effective", "not very effective", "no effect"]
    random.shuffle(choices)

    return PracticeItem(
        type_interaction=interaction,
        item_type="classification",
        question_text=question,
        correct_answer=correct,
        choices=choices,
    )


def _generate_reverse(interaction: TypeInteraction) -> PracticeItem:
    """
    'What type is [category_label] against [defender]?'
    Choices: correct attacker + 3 distractors.
    """
    attacker_val = interaction.attacker
    defender_val = interaction.defender
    category_label = _category_display(interaction.category)

    attacker_enum = PokemonType(attacker_val)
    defender_enum = PokemonType(defender_val)
    target_effectiveness = get_effectiveness(attacker_enum, defender_enum)

    question = f"What type is {category_label} against {defender_val}?"

    # Generate distractors: attackers that DO NOT have the same effectiveness against this defender
    all_types = get_all_types()
    distractors = [
        t.value for t in all_types
        if get_effectiveness(t, defender_enum) != target_effectiveness
    ]
    random.shuffle(distractors)
    distractors = distractors[:3]

    choices = distractors + [attacker_val]
    random.shuffle(choices)

    return PracticeItem(
        type_interaction=interaction,
        item_type="reverse",
        question_text=question,
        correct_answer=attacker_val,
        choices=choices,
    )


def _category_display(category: str) -> str:
    """Convert category DB value to human-readable label."""
    return {
        "super_effective": "super effective",
        "not_very_effective": "not very effective",
        "no_effect": "has no effect",
    }.get(category, category)
