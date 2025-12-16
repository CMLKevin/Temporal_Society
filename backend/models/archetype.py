"""
Archetype definitions for the 18 behavioral clusters.

Instead of generating 100+ unique personas via LLM (expensive), we define
18 behavioral archetypes and sample individual personas from them with
±15% variation.
"""

import numpy as np
from typing import Optional

from .agent import Agent
from config import (
    REF_ADAPT_RATE_GAIN,
    REF_ADAPT_RATE_LOSS,
    STRESS_RECOVERY_RATE,
)


# =============================================================================
# The Eighteen Archetypes
# =============================================================================
# Each archetype defines baseline behavioral parameters. Individual agents
# are sampled from archetypes with variation to create realistic diversity.

ARCHETYPES = {
    0: {
        "name": "Optimistic Engager",
        "description": "Positive, active, quick to share good news",
        "mood_baseline": 0.4,
        "volatility": 0.3,
        "inertia": 0.4,
        "stress_sensitivity": 0.3,
        "primary_resilience": "resilient",
        "susceptibility": 0.5,
        "influence": 0.6,  # Higher influence - shares sentiment
    },
    1: {
        "name": "Anxious Observer",
        "description": "Worried, attentive to threats, slow to recover",
        "mood_baseline": -0.1,
        "volatility": 0.5,
        "inertia": 0.6,
        "stress_sensitivity": 0.8,
        "primary_resilience": "chronic",
        "susceptibility": 0.7,  # Absorbs negative news easily
        "influence": 0.3,
    },
    2: {
        "name": "Steady Professional",
        "description": "Measured, low volatility, reference-dependent",
        "mood_baseline": 0.1,
        "volatility": 0.2,
        "inertia": 0.7,
        "stress_sensitivity": 0.4,
        "primary_resilience": "resilient",
        "susceptibility": 0.4,
        "influence": 0.5,
    },
    3: {
        "name": "Reactive Amplifier",
        "description": "High influence, high volatility, spreads sentiment",
        "mood_baseline": 0.0,
        "volatility": 0.7,
        "inertia": 0.3,
        "stress_sensitivity": 0.5,
        "primary_resilience": "recovery",
        "susceptibility": 0.5,
        "influence": 0.8,  # High influence - amplifies sentiment
    },
    4: {
        "name": "Skeptical Analyst",
        "description": "Questions everything, slow to shift, low susceptibility",
        "mood_baseline": 0.0,
        "volatility": 0.2,
        "inertia": 0.8,
        "stress_sensitivity": 0.3,
        "primary_resilience": "resilient",
        "susceptibility": 0.2,  # Hard to influence
        "influence": 0.4,
    },
    5: {
        "name": "Empathetic Connector",
        "description": "High susceptibility, absorbs network mood",
        "mood_baseline": 0.2,
        "volatility": 0.4,
        "inertia": 0.5,
        "stress_sensitivity": 0.6,
        "primary_resilience": "recovery",
        "susceptibility": 0.8,  # Very susceptible to others
        "influence": 0.6,
    },
    6: {
        "name": "Disengaged Lurker",
        "description": "Low influence, low susceptibility, minimal reaction",
        "mood_baseline": 0.0,
        "volatility": 0.1,
        "inertia": 0.9,
        "stress_sensitivity": 0.2,
        "primary_resilience": "resilient",
        "susceptibility": 0.1,  # Barely affected by network
        "influence": 0.1,
    },
    7: {
        "name": "Passionate Advocate",
        "description": "Strong opinions, high influence, polarizing",
        "mood_baseline": 0.0,
        "volatility": 0.6,
        "inertia": 0.4,
        "stress_sensitivity": 0.5,
        "primary_resilience": "delayed",
        "susceptibility": 0.3,
        "influence": 0.9,  # Very high influence
    },
    # =========================================================================
    # Additional Archetypes (8-17)
    # =========================================================================
    8: {
        "name": "Pragmatic Realist",
        "description": "Fact-focused, practical, assesses situations objectively",
        "mood_baseline": 0.0,
        "volatility": 0.25,
        "inertia": 0.6,
        "stress_sensitivity": 0.4,
        "primary_resilience": "resilient",
        "susceptibility": 0.35,
        "influence": 0.5,
    },
    9: {
        "name": "Nostalgic Traditionalist",
        "description": "Values stability, compares to past, resistant to change",
        "mood_baseline": -0.1,
        "volatility": 0.35,
        "inertia": 0.75,
        "stress_sensitivity": 0.5,
        "primary_resilience": "chronic",
        "susceptibility": 0.3,
        "influence": 0.4,
    },
    10: {
        "name": "Curious Explorer",
        "description": "Open-minded, adaptable, seeks diverse perspectives",
        "mood_baseline": 0.25,
        "volatility": 0.4,
        "inertia": 0.35,
        "stress_sensitivity": 0.35,
        "primary_resilience": "recovery",
        "susceptibility": 0.6,
        "influence": 0.5,
    },
    11: {
        "name": "Protective Guardian",
        "description": "Family-focused, community-minded, alert to risks",
        "mood_baseline": 0.15,
        "volatility": 0.45,
        "inertia": 0.55,
        "stress_sensitivity": 0.65,
        "primary_resilience": "delayed",
        "susceptibility": 0.5,
        "influence": 0.55,
    },
    12: {
        "name": "Cynical Veteran",
        "description": "Seen it all, low trust in institutions, expects disappointment",
        "mood_baseline": -0.2,
        "volatility": 0.25,
        "inertia": 0.8,
        "stress_sensitivity": 0.35,
        "primary_resilience": "chronic",
        "susceptibility": 0.15,
        "influence": 0.35,
    },
    13: {
        "name": "Hopeful Idealist",
        "description": "Believes in positive outcomes, resilient optimism, trusting",
        "mood_baseline": 0.35,
        "volatility": 0.35,
        "inertia": 0.45,
        "stress_sensitivity": 0.4,
        "primary_resilience": "resilient",
        "susceptibility": 0.55,
        "influence": 0.6,
    },
    14: {
        "name": "Competitive Achiever",
        "description": "Success-driven, views events as opportunities or threats",
        "mood_baseline": 0.1,
        "volatility": 0.5,
        "inertia": 0.4,
        "stress_sensitivity": 0.55,
        "primary_resilience": "recovery",
        "susceptibility": 0.4,
        "influence": 0.65,
    },
    15: {
        "name": "Quiet Contemplator",
        "description": "Deep thinker, slow to react, forms lasting opinions",
        "mood_baseline": 0.05,
        "volatility": 0.15,
        "inertia": 0.85,
        "stress_sensitivity": 0.3,
        "primary_resilience": "delayed",
        "susceptibility": 0.25,
        "influence": 0.3,
    },
    16: {
        "name": "Social Harmonizer",
        "description": "Seeks consensus, uncomfortable with conflict, peacemaker",
        "mood_baseline": 0.2,
        "volatility": 0.3,
        "inertia": 0.5,
        "stress_sensitivity": 0.5,
        "primary_resilience": "recovery",
        "susceptibility": 0.7,
        "influence": 0.45,
    },
    17: {
        "name": "Contrarian Challenger",
        "description": "Questions mainstream, independent thinker, provocative",
        "mood_baseline": -0.05,
        "volatility": 0.55,
        "inertia": 0.35,
        "stress_sensitivity": 0.4,
        "primary_resilience": "resilient",
        "susceptibility": 0.15,
        "influence": 0.7,
    },
}


def sample_resilience(primary: str, rng: Optional[np.random.Generator] = None) -> str:
    """
    Sample resilience type with primary type weighted at 70%.

    Args:
        primary: The archetype's primary resilience type
        rng: Random number generator (uses default if None)

    Returns:
        Sampled resilience type string
    """
    if rng is None:
        rng = np.random.default_rng()

    # Base weights for all types
    weights = {
        "resilient": 0.1,
        "recovery": 0.1,
        "chronic": 0.1,
        "delayed": 0.1,
    }

    # Primary type gets 70% probability
    weights[primary] = 0.7

    types = list(weights.keys())
    probs = [weights[t] for t in types]

    return rng.choice(types, p=probs)


def _vary(
    base: float,
    spread: float = 0.15,
    min_val: float = -1.0,
    max_val: float = 1.0,
    rng: Optional[np.random.Generator] = None,
) -> float:
    """
    Add ±spread individual variation to a base value.

    Args:
        base: Base parameter value
        spread: Variation range (0.15 = ±15%)
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        rng: Random number generator

    Returns:
        Varied value clamped to [min_val, max_val]
    """
    if rng is None:
        rng = np.random.default_rng()

    multiplier = rng.uniform(1 - spread, 1 + spread)
    varied = base * multiplier

    return float(np.clip(varied, min_val, max_val))


NUM_ARCHETYPES = len(ARCHETYPES)


def generate_persona(
    archetype_id: int,
    persona_id: int,
    rng: Optional[np.random.Generator] = None,
) -> Agent:
    """
    Generate an individual persona by sampling from an archetype with noise.

    Args:
        archetype_id: Index of the archetype (0-17)
        persona_id: Unique identifier for this persona
        rng: Random number generator for reproducibility

    Returns:
        Agent instance with individualized parameters
    """
    if rng is None:
        rng = np.random.default_rng()

    if archetype_id not in ARCHETYPES:
        raise ValueError(f"Invalid archetype_id: {archetype_id}. Must be 0-{NUM_ARCHETYPES - 1}.")

    arch = ARCHETYPES[archetype_id]

    # Sample mood parameters with variation
    mood_baseline = _vary(arch["mood_baseline"], rng=rng)
    mood_volatility = _vary(arch["volatility"], min_val=0.0, max_val=1.0, rng=rng)
    mood_inertia = _vary(arch["inertia"], min_val=0.0, max_val=1.0, rng=rng)

    # Initialize mood at baseline (with slight variation)
    initial_mood = _vary(mood_baseline, spread=0.1, rng=rng)

    # Reference point parameters
    ref_adapt_gain = _vary(REF_ADAPT_RATE_GAIN, min_val=0.1, max_val=0.5, rng=rng)
    ref_adapt_loss = _vary(REF_ADAPT_RATE_LOSS, min_val=0.05, max_val=0.3, rng=rng)

    # Stress parameters
    stress_sensitivity = _vary(
        arch["stress_sensitivity"], min_val=0.0, max_val=1.0, rng=rng
    )
    stress_recovery = _vary(STRESS_RECOVERY_RATE, min_val=0.05, max_val=0.2, rng=rng)

    # Start with some baseline stress (0.1 to 0.3)
    initial_stress = rng.uniform(0.1, 0.3)

    # Sample resilience type (weighted toward archetype's primary)
    resilience_type = sample_resilience(arch["primary_resilience"], rng=rng)

    # Network parameters
    susceptibility = _vary(arch["susceptibility"], min_val=0.0, max_val=1.0, rng=rng)
    influence = _vary(arch["influence"], min_val=0.0, max_val=1.0, rng=rng)

    return Agent(
        id=persona_id,
        archetype=archetype_id,
        archetype_name=arch["name"],
        mood=initial_mood,
        mood_baseline=mood_baseline,
        mood_volatility=mood_volatility,
        mood_inertia=mood_inertia,
        reference_point=0.0,  # Start neutral
        ref_adapt_rate_gain=ref_adapt_gain,
        ref_adapt_rate_loss=ref_adapt_loss,
        stress=initial_stress,
        stress_sensitivity=stress_sensitivity,
        stress_recovery=stress_recovery,
        resilience_type=resilience_type,
        days_since_major_event=None,
        last_major_impact=None,
        susceptibility=susceptibility,
        influence=influence,
        network_position=None,  # Set after network generation
    )


def generate_population(
    n_agents: int,
    rng: Optional[np.random.Generator] = None,
) -> list[Agent]:
    """
    Generate a population of agents distributed across archetypes.

    Distribution is roughly uniform across all 18 archetypes.

    Args:
        n_agents: Total number of agents to generate
        rng: Random number generator for reproducibility

    Returns:
        List of Agent instances
    """
    if rng is None:
        rng = np.random.default_rng()

    agents = []

    for i in range(n_agents):
        # Distribute evenly across all archetypes
        archetype_id = i % NUM_ARCHETYPES

        agent = generate_persona(archetype_id, i, rng=rng)
        agents.append(agent)

    return agents
