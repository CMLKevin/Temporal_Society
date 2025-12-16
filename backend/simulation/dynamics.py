"""
Core mathematical dynamics for agent state evolution.

Implements:
- Mood dynamics (Ornstein-Uhlenbeck mean-reverting process)
- Stress accumulation and decay (Allostatic load model)
- Reference point adaptation (Koszegi-Rabin model)
- Prospect theory value function
- Resilience trajectories (Bonanno model)
"""

import numpy as np
from typing import Optional

from models.agent import Agent
from config import (
    LOSS_AVERSION,
    DIMINISHING_SENSITIVITY,
    MOOD_REVERSION_BASE_DAYS,
    MOOD_NOISE_COEFFICIENT,
    STRESS_MOOD_PENALTY_COEFFICIENT,
    RESILIENT_DECAY_TAU,
    RECOVERY_DECAY_TAU,
    CHRONIC_FLOOR,
    CHRONIC_DECAY_TAU,
    DELAYED_PEAK_DAY,
    DELAYED_PEAK_MULTIPLIER,
    DELAYED_DECAY_TAU,
)


# =============================================================================
# Mood Dynamics (Ornstein-Uhlenbeck Process)
# =============================================================================


def update_mood(
    agent: Agent,
    dt: float = 1.0,
    rng: Optional[np.random.Generator] = None,
) -> None:
    """
    Update agent's mood via mean-reverting stochastic process.

    The Ornstein-Uhlenbeck process models mood as:
        d(mood) = θ × (baseline - mood) × dt + σ × dW

    Where:
        θ = 1 / (30 × mood_inertia) — mean reversion speed
        σ = 0.02 × mood_volatility — noise magnitude
        dW = Gaussian noise increment

    High inertia → slower return to baseline
    High volatility → larger random fluctuations

    Args:
        agent: Agent to update (modified in-place)
        dt: Time step in days (default 1.0)
        rng: Random number generator
    """
    if rng is None:
        rng = np.random.default_rng()

    # Mean reversion rate: high inertia = slow reversion
    # Avoid division by zero with minimum inertia
    effective_inertia = max(agent.mood_inertia, 0.01)
    theta = 1.0 / (MOOD_REVERSION_BASE_DAYS * effective_inertia)

    # Noise magnitude: high volatility = large fluctuations
    sigma = MOOD_NOISE_COEFFICIENT * agent.mood_volatility

    # Mean reversion component (pull toward baseline)
    reversion = theta * (agent.mood_baseline - agent.mood) * dt

    # Stochastic component (Wiener process increment)
    # Standard deviation scales with sqrt(dt)
    noise = sigma * rng.normal(0, np.sqrt(dt))

    # Update mood
    agent.mood = agent.mood + reversion + noise

    # Clamp to valid range
    agent.clamp_mood()


# =============================================================================
# Stress Dynamics (Allostatic Load)
# =============================================================================


def update_stress(
    agent: Agent,
    event_stress_impact: float = 0.0,
    dt: float = 1.0,
) -> float:
    """
    Update agent's stress level with accumulation and decay.

    Stress accumulates from negative events (scaled by sensitivity) and
    decays exponentially toward zero during recovery.

    Args:
        agent: Agent to update (modified in-place)
        event_stress_impact: Stress from current event (0 if no event)
        dt: Time step in days

    Returns:
        Mood penalty from high stress (negative value to be added to mood)
    """
    # Accumulation from event (only positive stress impacts add stress)
    if event_stress_impact > 0:
        accumulation = event_stress_impact * agent.stress_sensitivity
    else:
        accumulation = 0.0

    # Daily recovery (exponential decay toward zero)
    # decay = current_stress × recovery_rate × dt
    recovery = agent.stress * agent.stress_recovery * dt

    # Update stress level
    agent.stress = agent.stress + accumulation - recovery

    # Clamp to valid range
    agent.clamp_stress()

    # Calculate mood penalty from stress
    # High stress depresses mood
    mood_penalty = -STRESS_MOOD_PENALTY_COEFFICIENT * agent.stress

    return mood_penalty


def is_cognitively_impaired(agent: Agent) -> bool:
    """
    Check if agent is above the stress threshold for cognitive impairment.

    When impaired:
    - Reduced susceptibility to positive influence
    - Increased susceptibility to negative influence
    - Higher noise in decision-making

    Args:
        agent: Agent to check

    Returns:
        True if stress > 0.7
    """
    from ..config import STRESS_IMPAIRMENT_THRESHOLD

    return agent.stress > STRESS_IMPAIRMENT_THRESHOLD


# =============================================================================
# Reference Point Adaptation (Koszegi-Rabin Model)
# =============================================================================


def update_reference_point(agent: Agent, event_valence: float) -> None:
    """
    Update agent's reference point with asymmetric adaptation.

    Reference points shift:
    - Faster after gains (upward adaptation)
    - Slower after losses (downward adaptation)

    This creates the "hedonic treadmill" effect where good experiences
    raise expectations faster than bad experiences lower them.

    Args:
        agent: Agent to update (modified in-place)
        event_valence: Objective valence of the event [-1, 1]
    """
    if event_valence > agent.reference_point:
        # Gain domain: adapt upward relatively quickly
        delta = agent.ref_adapt_rate_gain * (event_valence - agent.reference_point)
    else:
        # Loss domain: adapt downward slowly
        delta = agent.ref_adapt_rate_loss * (event_valence - agent.reference_point)

    agent.reference_point = agent.reference_point + delta

    # Clamp to valid range
    agent.clamp_reference_point()


# =============================================================================
# Prospect Theory Value Function
# =============================================================================


def subjective_value(objective_value: float, reference_point: float) -> float:
    """
    Compute subjective (psychological) value using Prospect Theory.

    The value function is:
    - Concave in gains (diminishing sensitivity)
    - Convex in losses (diminishing sensitivity)
    - Steeper for losses than gains (loss aversion)

    v(x) = x^α           if x ≥ 0 (gain)
    v(x) = -λ × |x|^α    if x < 0 (loss)

    Where:
        α = 0.88 (diminishing sensitivity)
        λ = 2.25 (loss aversion coefficient)

    Args:
        objective_value: Objective event valence [-1, 1]
        reference_point: Agent's current reference point [-1, 1]

    Returns:
        Subjective value (psychological impact)
    """
    # Deviation from reference point
    x = objective_value - reference_point

    if x >= 0:
        # Gain domain
        return x ** DIMINISHING_SENSITIVITY
    else:
        # Loss domain: losses hurt λ times more
        return -LOSS_AVERSION * (abs(x) ** DIMINISHING_SENSITIVITY)


# =============================================================================
# Resilience Trajectories (Bonanno Model)
# =============================================================================


def apply_resilience_trajectory(
    agent: Agent,
    days_elapsed: int,
    initial_impact: float,
) -> float:
    """
    Model how an event's effect persists over time based on resilience type.

    Four trajectory patterns (from Bonanno's research):

    1. Resilient (50% of population):
       - Quick return to baseline
       - 90% recovered by day 7
       - exp(-t/3)

    2. Recovery (25% of population):
       - Slower but eventual recovery
       - 90% recovered by day 60
       - exp(-t/25)

    3. Chronic (15% of population):
       - Minimal recovery
       - Plateaus at 60% of initial impact
       - 0.6 + 0.4 × exp(-t/10)

    4. Delayed (10% of population):
       - Impact grows initially
       - Peaks at day 14
       - Then slowly fades
       - Complex piecewise function

    Args:
        agent: Agent (for resilience_type)
        days_elapsed: Days since the major event
        initial_impact: Original impact magnitude

    Returns:
        Current residual impact (fraction of initial impact still active)
    """
    t = days_elapsed

    if agent.resilience_type == "resilient":
        # Quick return to baseline: 90% recovered by day 7
        # exp(-7/3) ≈ 0.1
        return initial_impact * np.exp(-t / RESILIENT_DECAY_TAU)

    elif agent.resilience_type == "recovery":
        # Slower recovery: 90% recovered by day 60
        # exp(-60/25) ≈ 0.1
        return initial_impact * np.exp(-t / RECOVERY_DECAY_TAU)

    elif agent.resilience_type == "chronic":
        # Minimal recovery: plateaus at 60% of initial impact
        # Asymptote: 0.6 × initial_impact
        floor_component = CHRONIC_FLOOR * initial_impact
        decay_component = (1 - CHRONIC_FLOOR) * initial_impact * np.exp(
            -t / CHRONIC_DECAY_TAU
        )
        return floor_component + decay_component

    elif agent.resilience_type == "delayed":
        # Impact grows initially, peaks at day 14, then slowly fades
        if t < DELAYED_PEAK_DAY:
            # Growing phase: linear increase to peak
            growth_fraction = t / DELAYED_PEAK_DAY
            return initial_impact * (1 + (DELAYED_PEAK_MULTIPLIER - 1) * growth_fraction)
        else:
            # Decay phase: exponential decay from peak
            days_since_peak = t - DELAYED_PEAK_DAY
            peak_impact = initial_impact * DELAYED_PEAK_MULTIPLIER
            return peak_impact * np.exp(-days_since_peak / DELAYED_DECAY_TAU)

    else:
        # Unknown type: default to resilient behavior
        return initial_impact * np.exp(-t / RESILIENT_DECAY_TAU)


def get_resilience_curve(
    resilience_type: str,
    initial_impact: float = 1.0,
    days: int = 60,
) -> list[float]:
    """
    Generate the full resilience trajectory curve for visualization.

    Args:
        resilience_type: Type of resilience trajectory
        initial_impact: Initial impact magnitude
        days: Number of days to simulate

    Returns:
        List of residual impact values for each day
    """
    # Create a minimal agent just for the resilience type
    from models.agent import Agent

    dummy_agent = Agent(
        id=0,
        archetype=0,
        archetype_name="dummy",
        mood=0.0,
        mood_baseline=0.0,
        mood_volatility=0.3,
        mood_inertia=0.5,
        reference_point=0.0,
        ref_adapt_rate_gain=0.3,
        ref_adapt_rate_loss=0.15,
        stress=0.0,
        stress_sensitivity=0.5,
        stress_recovery=0.1,
        resilience_type=resilience_type,
        susceptibility=0.5,
        influence=0.5,
    )

    curve = []
    for day in range(days):
        residual = apply_resilience_trajectory(dummy_agent, day, initial_impact)
        curve.append(residual)

    return curve
