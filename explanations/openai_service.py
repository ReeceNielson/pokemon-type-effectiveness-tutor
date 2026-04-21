"""
OpenAI explanation service.

Generates mnemonics, analogies, and intuitive explanations for
difficult-to-remember type effectiveness relationships.

Uses a cache-first pattern: check the database before calling the API.
"""

import logging

from django.conf import settings

from domain.models import TypeInteraction
from .models import CachedExplanation

logger = logging.getLogger(__name__)

# Default model — overridable via settings
DEFAULT_MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = """You are a Pokémon type effectiveness tutor. Your job is to help \
learners remember which Pokémon types are effective against others.

When given a type interaction, provide a short, memorable explanation using:
- A mnemonic device, analogy, or real-world comparison.
- Keep it to 1-2 sentences and make it fun.
- CRITICAL: Do NOT mention the effectiveness category (e.g., 'super effective', 'weak') by name.
- CRITICAL: Do NOT explicitly state the answer. Instead, describe a relationship that implies the answer.
- Focus on why the relationship makes sense in the natural world (e.g., fire burns wood)."""

USER_PROMPT_TEMPLATE = """Provide a subtle hint/analogy about the relationship between {attacker} \
and {defender} in Pokémon. The hint should imply {category_label} without explicitly stating it."""


def get_explanation(interaction: TypeInteraction) -> str:
    """
    Get an LLM-generated explanation for a type interaction.

    Uses cache-first pattern: returns cached explanation if available,
    otherwise calls OpenAI and caches the result.

    Args:
        interaction: The TypeInteraction to explain.

    Returns:
        A string explanation. Falls back to a generic message on error.
    """
    # Check cache first
    cached = CachedExplanation.objects.filter(
        type_interaction=interaction
    ).first()

    if cached:
        return cached.text

    # Generate via OpenAI
    try:
        explanation_text = _call_openai(interaction)
    except Exception:
        logger.exception("Failed to generate explanation for %s", interaction)
        explanation_text = (
            f"Think about the relationship between {interaction.attacker} "
            f"and {interaction.defender} in the natural world."
        )
        return explanation_text

    # Cache for future use
    CachedExplanation.objects.create(
        type_interaction=interaction,
        text=explanation_text,
        model_used=_get_model(),
    )

    return explanation_text


def _call_openai(interaction: TypeInteraction) -> str:
    """
    Make an API call to OpenAI to generate an explanation.

    Raises:
        Exception: If the API call fails or openai is not configured.
    """
    import openai

    api_key = getattr(settings, "OPENAI_API_KEY", None)
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not configured. "
            "Set it in your .env file or Django settings."
        )

    client = openai.OpenAI(api_key=api_key)

    category_labels = {
        "super_effective": "super effective against",
        "not_very_effective": "not very effective against",
        "no_effect": "has no effect on",
    }
    category_label = category_labels.get(interaction.category, interaction.category)

    user_prompt = USER_PROMPT_TEMPLATE.format(
        attacker=interaction.attacker,
        defender=interaction.defender,
        category_label=category_label,
    )

    response = client.chat.completions.create(
        model=_get_model(),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=150,
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()


def _get_model() -> str:
    """Get the configured OpenAI model, with fallback to default."""
    return getattr(settings, "OPENAI_MODEL", DEFAULT_MODEL)
