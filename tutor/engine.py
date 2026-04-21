"""
Tutor engine — KC selection and session orchestration.

Implements the adaptive item selection logic that drives the learning loop.
"""

import random

from domain.knowledge_components import EffectivenessCategory
from domain.models import TypeInteraction
from learner.bkt import is_mastered, MASTERY_THRESHOLD
from learner.models import LearnerProfile, MasteryState


# Instructional sequence: categories are taught in this order
CATEGORY_SEQUENCE = [
    EffectivenessCategory.SUPER_EFFECTIVE,
    EffectivenessCategory.NO_EFFECT,
    EffectivenessCategory.NOT_VERY_EFFECTIVE,
]


def select_next_kc(
    learner: LearnerProfile,
    exclude_id: int | None = None,
) -> TypeInteraction | None:
    """
    Randomly select the next KC within the learner's current category.

    The selected KC will always differ from `exclude_id` (the one just
    answered), unless the category only contains a single KC.

    Priority tiers within the category pool (random within each tier):
    1. Attempted-but-not-mastered KCs
    2. Unseen KCs

    When every KC in the current category is mastered, the learner advances
    to the next category. Returns None when all categories are complete.
    """
    for _ in range(len(CATEGORY_SEQUENCE) + 1):  # +1 guards against bad data
        category_name = learner.current_category
        all_in_category = list(TypeInteraction.objects.filter(category=category_name))

        if not all_in_category:
            return None

        # Build the candidate pool — prefer a different type, but fall back to
        # the full set if the category has only one KC.
        pool = [kc for kc in all_in_category if kc.id != exclude_id] or all_in_category

        # Fetch mastery records for the pool
        pool_ids = [kc.id for kc in pool]
        mastery_map: dict[int, MasteryState] = {
            s.type_interaction_id: s
            for s in MasteryState.objects.filter(
                learner=learner,
                type_interaction_id__in=pool_ids,
            )
        }

        weak: list[TypeInteraction] = []
        unseen: list[TypeInteraction] = []

        for kc in pool:
            state = mastery_map.get(kc.id)
            if state is None:
                unseen.append(kc)
            elif not is_mastered(state):
                weak.append(kc)
            # mastered → ignored for selection

        # Priority 1: revisit weak KCs
        if weak:
            return random.choice(weak)

        # Priority 2: introduce an unseen KC
        if unseen:
            return random.choice(unseen)

        # The pool is fully mastered. Check whether the *whole* category is
        # mastered (the excluded KC might still be unmastered).
        all_ids = {kc.id for kc in all_in_category}
        mastered_in_category = set(
            MasteryState.objects.filter(
                learner=learner,
                type_interaction_id__in=all_ids,
                p_known__gte=MASTERY_THRESHOLD,
            ).values_list("type_interaction_id", flat=True)
        )

        if all_ids == mastered_in_category:
            # Entire category done — advance and loop
            if not _advance_category(learner):
                return None  # all categories complete
            exclude_id = None  # no exclusion needed in the fresh category
            continue

        # Only the excluded KC is left unmastered; allow it to avoid getting stuck
        if exclude_id is not None:
            excluded = TypeInteraction.objects.filter(id=exclude_id).first()
            if excluded:
                return excluded

        return None

    return None  # safety net


def _advance_category(learner: LearnerProfile) -> bool:
    """
    Advance the learner to the next instructional category.

    Returns True if there was a next category, False if all are done.
    """
    current = learner.current_category
    category_names = [c.value for c in CATEGORY_SEQUENCE]

    try:
        current_idx = category_names.index(current)
    except ValueError:
        return False

    if current_idx + 1 < len(category_names):
        learner.current_category = category_names[current_idx + 1]
        learner.save(update_fields=["current_category"])
        return True

    return False


def get_learner_progress(learner: LearnerProfile) -> dict:
    """
    Get a summary of the learner's overall progress.

    Returns:
        Dict with category-level mastery counts and percentages.
    """
    progress = {}
    for category in CATEGORY_SEQUENCE:
        cat_name = category.value
        total = TypeInteraction.objects.filter(category=cat_name).count()
        mastered = MasteryState.objects.filter(
            learner=learner,
            type_interaction__category=cat_name,
            p_known__gte=MASTERY_THRESHOLD,
        ).count()
        progress[cat_name] = {
            "total": total,
            "mastered": mastered,
            "percentage": (mastered / total * 100) if total > 0 else 0,
        }
    return progress
