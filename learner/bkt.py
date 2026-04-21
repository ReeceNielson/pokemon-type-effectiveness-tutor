"""
Bayesian Knowledge Tracing (BKT) algorithm.

Implements the standard BKT update equations for tracking learner mastery
of individual knowledge components.

References:
    Corbett, A. T., & Anderson, J. R. (1994). Knowledge tracing:
    Modeling the acquisition of procedural knowledge.
"""

from .models import MasteryState


# Default BKT parameters — can be overridden per KC based on intuitiveness
BKT_DEFAULTS = {
    "high": {    # Intuitive KCs — learners likely already know these
        "p_init": 0.4,
        "p_transit": 0.3,
        "p_slip": 0.05,
        "p_guess": 0.25,
    },
    "medium": {  # Average difficulty KCs
        "p_init": 0.2,
        "p_transit": 0.2,
        "p_slip": 0.1,
        "p_guess": 0.2,
    },
    "low": {     # Non-intuitive KCs — learners need more help
        "p_init": 0.05,
        "p_transit": 0.15,
        "p_slip": 0.12,
        "p_guess": 0.15,
    },
}

MASTERY_THRESHOLD = 0.95


def update_mastery(mastery: MasteryState, is_correct: bool) -> MasteryState:
    """
    Apply one BKT update step given an observed response.

    This updates P(L_n) → P(L_{n+1}) using the standard BKT equations:

    1. Posterior: P(L_n | obs) using Bayes' rule
    2. Transition: P(L_{n+1}) = P(L_n | obs) + (1 - P(L_n | obs)) * P(T)

    Args:
        mastery: The current MasteryState (will be mutated and returned).
        is_correct: Whether the learner answered correctly.

    Returns:
        The updated MasteryState (same object, mutated in place).
    """
    p_l = mastery.p_known
    p_s = mastery.p_slip
    p_g = mastery.p_guess
    p_t = mastery.p_transit

    # Step 1: Compute posterior P(L_n | observation)
    if is_correct:
        # P(correct) = P(L) * (1 - P(S)) + (1 - P(L)) * P(G)
        p_correct = p_l * (1 - p_s) + (1 - p_l) * p_g
        p_posterior = (p_l * (1 - p_s)) / p_correct if p_correct > 0 else p_l
    else:
        # P(incorrect) = P(L) * P(S) + (1 - P(L)) * (1 - P(G))
        p_incorrect = p_l * p_s + (1 - p_l) * (1 - p_g)
        p_posterior = (p_l * p_s) / p_incorrect if p_incorrect > 0 else p_l

    # Step 2: Apply learning transition
    p_new = p_posterior + (1 - p_posterior) * p_t

    # Clamp to [0, 1]
    mastery.p_known = max(0.0, min(1.0, p_new))

    # Update tracking counters
    mastery.attempts += 1
    if is_correct:
        mastery.correct_attempts += 1

    return mastery


def is_mastered(mastery: MasteryState, threshold: float = MASTERY_THRESHOLD) -> bool:
    """Check if a KC is considered mastered."""
    return mastery.p_known >= threshold


def get_default_params(intuitiveness: str) -> dict[str, float]:
    """
    Get default BKT parameters for a given intuitiveness level.

    Args:
        intuitiveness: One of 'high', 'medium', 'low'

    Returns:
        Dict with keys: p_init, p_transit, p_slip, p_guess
    """
    return BKT_DEFAULTS.get(intuitiveness, BKT_DEFAULTS["medium"]).copy()
