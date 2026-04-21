"""
Tutor views — API endpoints for the learning flow.

Handles the quiz loop: get next item, submit answer, get hints.
"""

import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from domain.models import TypeInteraction
from learner.bkt import update_mastery, get_default_params
from learner.models import LearnerProfile, MasteryState
from explanations.openai_service import get_explanation

from .engine import select_next_kc, get_learner_progress
from .items import generate_item
from .models import PracticeSession, PracticeAttempt


@login_required
@require_GET
def next_item(request):
    """
    GET /tutor/next/

    Select the next KC and generate a practice item.
    Returns JSON with question, choices, and metadata.
    """
    learner = _get_or_create_learner(request.user)

    # Get or create active session
    session = PracticeSession.objects.filter(
        learner=learner, is_active=True
    ).first()
    if not session:
        session = PracticeSession.objects.create(learner=learner)

    # Select next KC, avoiding the type just answered if provided
    exclude_id_raw = request.GET.get("exclude_id")
    exclude_id = int(exclude_id_raw) if exclude_id_raw else None
    interaction = select_next_kc(learner, exclude_id=exclude_id)
    if interaction is None:
        return JsonResponse({
            "complete": True,
            "message": "Congratulations! You've mastered all type relationships!",
        })

    # Generate practice item
    item = generate_item(interaction)

    return JsonResponse({
        "complete": False,
        "session_id": session.id,
        "interaction_id": interaction.id,
        "item_type": item.item_type,
        "question": item.question_text,
        "choices": item.choices,
    })


@login_required
@require_POST
def submit_answer(request):
    """
    POST /tutor/submit/

    Submit an answer for the current item. Updates BKT and returns feedback.

    Body: {
        "session_id": int,
        "interaction_id": int,
        "answer": str,
        "item_type": str,
        "question": str,
    }
    """
    data = json.loads(request.body)
    learner = _get_or_create_learner(request.user)

    interaction = TypeInteraction.objects.get(id=data["interaction_id"])
    session = PracticeSession.objects.get(id=data["session_id"])

    answer = data["answer"]
    item = generate_item(interaction, item_type=data.get("item_type"))
    is_correct = answer == item.correct_answer

    # Record the attempt
    PracticeAttempt.objects.create(
        session=session,
        type_interaction=interaction,
        item_type=data.get("item_type", "multiple_choice"),
        question_text=data.get("question", ""),
        learner_answer=answer,
        correct_answer=item.correct_answer,
        is_correct=is_correct,
    )

    # Update BKT mastery
    mastery = _get_or_create_mastery(learner, interaction)
    update_mastery(mastery, is_correct)
    mastery.last_attempted = timezone.now()
    mastery.save()

    return JsonResponse({
        "is_correct": is_correct,
        "correct_answer": item.correct_answer,
        "mastery": round(mastery.p_known, 3),
        "is_mastered": mastery.is_mastered,
    })


@login_required
@require_GET
def get_hint(request):
    """
    GET /tutor/hint/?interaction_id=<id>&level=<1|2|3>

    Get a hint for the given KC.
    Level 1: light cue (rule-based)
    Level 2: mnemonic/analogy (LLM)
    Level 3: explicit answer
    """
    interaction_id = request.GET.get("interaction_id")
    level = int(request.GET.get("level", 1))

    interaction = TypeInteraction.objects.get(id=interaction_id)

    if level == 1:
        hint = _light_cue(interaction)
    elif level == 2:
        hint = get_explanation(interaction)
    else:
        hint = _explicit_rule(interaction)

    return JsonResponse({
        "hint": hint,
        "level": level,
    })


@login_required
@require_GET
def progress(request):
    """
    GET /tutor/progress/

    Return the learner's overall mastery progress.
    """
    learner = _get_or_create_learner(request.user)
    return JsonResponse(get_learner_progress(learner))


# ── Helpers ──────────────────────────────────────────────────────────


def _get_or_create_learner(user) -> LearnerProfile:
    """Get or create a LearnerProfile for the given Django user."""
    profile, _ = LearnerProfile.objects.get_or_create(user=user)
    return profile


def _get_or_create_mastery(
    learner: LearnerProfile,
    interaction: TypeInteraction,
) -> MasteryState:
    """Get or create a MasteryState for a learner-KC pair."""
    mastery, created = MasteryState.objects.get_or_create(
        learner=learner,
        type_interaction=interaction,
        defaults=_mastery_defaults(interaction),
    )
    return mastery


def _mastery_defaults(interaction: TypeInteraction) -> dict:
    """Get default BKT params based on KC intuitiveness."""
    params = get_default_params(interaction.intuitiveness)
    return {
        "p_known": params["p_init"],
        "p_init": params["p_init"],
        "p_transit": params["p_transit"],
        "p_slip": params["p_slip"],
        "p_guess": params["p_guess"],
    }


def _light_cue(interaction: TypeInteraction) -> str:
    """Generate a light hint based on type categories."""
    return (
        f"Think about the relationship between "
        f"{interaction.attacker} and {interaction.defender} types. "
        f"Consider what happens in nature or logic."
    )


def _explicit_rule(interaction: TypeInteraction) -> str:
    """Give the explicit answer."""
    labels = {
        "super_effective": "super effective against",
        "not_very_effective": "not very effective against",
        "no_effect": "has no effect on",
    }
    label = labels.get(interaction.category, interaction.category)
    return f"{interaction.attacker} is {label} {interaction.defender}."
