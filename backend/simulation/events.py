"""
Event processing pipeline.

Handles the application of external events to the agent population,
including prospect-theoretic valuation, mood shocks, stress accumulation,
and network influence propagation.
"""

import numpy as np
from typing import Optional
from dataclasses import dataclass

from models.agent import Agent
from config import (
    EVENT_MOOD_SHOCK_SCALE,
    MAJOR_EVENT_THRESHOLD,
    INDIVIDUAL_VARIATION_MIN,
    INDIVIDUAL_VARIATION_MAX,
    EVENT_INFLUENCE_ROUNDS,
    EVENT_INFLUENCE_DT,
)
from simulation.dynamics import subjective_value, update_reference_point
from simulation.network_influence import propagate_influence


@dataclass
class ArchetypeImpact:
    """
    Represents how an archetype interprets an event.

    These values come from LLM interpretation of the event description
    for each archetype, but for Phase 1 we provide a way to specify
    them directly.
    """

    valence: float  # How positive/negative [-1, 1]
    stress: float   # Stress impact [0, 1]
    relevance: float  # How relevant to this archetype [0, 1]
    reasoning: str = ""  # Optional explanation


def process_event(
    agents: list[Agent],
    event_archetype_impacts: dict[int, ArchetypeImpact],
    adjacency_matrix: np.ndarray,
    rng: Optional[np.random.Generator] = None,
) -> dict:
    """
    Process an event's impact on all agents.

    Pipeline for each agent:
    1. Get archetype-level interpretation
    2. Add ±20% individual variation
    3. Compute subjective value vs reference point (prospect theory)
    4. Scale by relevance
    5. Apply mood shock
    6. Update reference point
    7. Accumulate stress (if negative)
    8. Mark major events for resilience tracking

    Then run network influence propagation to spread the reaction.

    Args:
        agents: List of agents (modified in-place)
        event_archetype_impacts: Dict mapping archetype_id to ArchetypeImpact
        adjacency_matrix: Network adjacency matrix
        rng: Random number generator for individual variation

    Returns:
        Dict with event processing statistics
    """
    if rng is None:
        rng = np.random.default_rng()

    stats = {
        "agents_processed": 0,
        "major_events_triggered": 0,
        "total_mood_shift": 0.0,
        "total_stress_added": 0.0,
    }

    for agent in agents:
        # Get archetype-level interpretation
        arch_impact = event_archetype_impacts.get(agent.archetype)

        if arch_impact is None:
            # Skip if no interpretation for this archetype
            continue

        # Add individual variation (±20%)
        variation = rng.uniform(INDIVIDUAL_VARIATION_MIN, INDIVIDUAL_VARIATION_MAX)
        individual_valence = arch_impact.valence * variation

        variation = rng.uniform(INDIVIDUAL_VARIATION_MIN, INDIVIDUAL_VARIATION_MAX)
        individual_stress = arch_impact.stress * variation

        relevance = arch_impact.relevance

        # Compute subjective value relative to reference point
        # This implements prospect theory: losses loom larger than gains
        subjective = subjective_value(individual_valence, agent.reference_point)

        # Scale by relevance (irrelevant events have muted impact)
        effective_impact = subjective * relevance

        # Apply mood shock
        mood_shock = EVENT_MOOD_SHOCK_SCALE * effective_impact
        old_mood = agent.mood
        agent.mood = agent.mood + mood_shock
        agent.clamp_mood()

        stats["total_mood_shift"] += agent.mood - old_mood

        # Update reference point (asymmetric adaptation)
        update_reference_point(agent, individual_valence)

        # Accumulate stress (only from negative events)
        if individual_valence < 0:
            stress_to_add = individual_stress * agent.stress_sensitivity
            agent.stress = agent.stress + stress_to_add
            agent.clamp_stress()
            stats["total_stress_added"] += stress_to_add

        # Mark for resilience trajectory tracking if major event
        if abs(effective_impact) > MAJOR_EVENT_THRESHOLD:
            agent.days_since_major_event = 0
            agent.last_major_impact = effective_impact
            stats["major_events_triggered"] += 1

        stats["agents_processed"] += 1

    # Run network influence propagation
    # 3 rounds to simulate rapid spread after event
    for _ in range(EVENT_INFLUENCE_ROUNDS):
        propagate_influence(agents, adjacency_matrix, dt=EVENT_INFLUENCE_DT)

    # Compute averages
    if stats["agents_processed"] > 0:
        stats["avg_mood_shift"] = stats["total_mood_shift"] / stats["agents_processed"]
        stats["avg_stress_added"] = stats["total_stress_added"] / stats["agents_processed"]
    else:
        stats["avg_mood_shift"] = 0.0
        stats["avg_stress_added"] = 0.0

    return stats


def create_uniform_event_impact(
    valence: float,
    stress: float,
    relevance: float = 1.0,
    reasoning: str = "",
) -> dict[int, ArchetypeImpact]:
    """
    Create event impacts that are uniform across all archetypes.

    Useful for testing or when archetype-specific interpretation
    is not needed.

    Args:
        valence: Event valence for all archetypes
        stress: Stress impact for all archetypes
        relevance: Relevance for all archetypes
        reasoning: Optional reasoning string

    Returns:
        Dict mapping all archetype IDs (0-17) to the same impact
    """
    from models.archetype import NUM_ARCHETYPES

    impact = ArchetypeImpact(
        valence=valence,
        stress=stress,
        relevance=relevance,
        reasoning=reasoning,
    )

    return {i: impact for i in range(NUM_ARCHETYPES)}


def create_archetype_event_impacts(
    base_valence: float,
    base_stress: float,
    archetype_modifiers: Optional[dict[int, dict]] = None,
) -> dict[int, ArchetypeImpact]:
    """
    Create archetype-specific event impacts with modifiers.

    Args:
        base_valence: Base event valence
        base_stress: Base stress impact
        archetype_modifiers: Optional dict of archetype_id -> {
            'valence_mult': float (multiplier for valence),
            'stress_mult': float (multiplier for stress),
            'relevance': float (0-1),
        }

    Returns:
        Dict mapping archetype IDs to ArchetypeImpact
    """
    from models.archetype import NUM_ARCHETYPES

    if archetype_modifiers is None:
        archetype_modifiers = {}

    impacts = {}

    for arch_id in range(NUM_ARCHETYPES):
        mods = archetype_modifiers.get(arch_id, {})

        valence_mult = mods.get("valence_mult", 1.0)
        stress_mult = mods.get("stress_mult", 1.0)
        relevance = mods.get("relevance", 1.0)

        impacts[arch_id] = ArchetypeImpact(
            valence=base_valence * valence_mult,
            stress=base_stress * stress_mult,
            relevance=relevance,
        )

    return impacts


# =============================================================================
# Example Event Templates
# =============================================================================

# These are example templates for common event types.
# In the full system, these would come from LLM interpretation.

EXAMPLE_EVENTS = {
    "tech_layoffs": {
        # A major tech company announces 10,000 layoffs
        "description": "Major tech company announces 10,000 layoffs",
        "archetype_impacts": {
            0: ArchetypeImpact(-0.3, 0.4, 0.7, "Concerned but optimistic about adaptation"),
            1: ArchetypeImpact(-0.7, 0.9, 0.9, "Deeply worried about job security"),
            2: ArchetypeImpact(-0.4, 0.5, 0.8, "Professionally concerned, analyzing impact"),
            3: ArchetypeImpact(-0.6, 0.6, 0.7, "Reacting strongly, spreading concerns"),
            4: ArchetypeImpact(-0.3, 0.3, 0.6, "Skeptical of reported numbers"),
            5: ArchetypeImpact(-0.5, 0.7, 0.8, "Empathizing with affected workers"),
            6: ArchetypeImpact(-0.2, 0.2, 0.4, "Minimal personal relevance"),
            7: ArchetypeImpact(-0.5, 0.5, 0.8, "Advocating for worker protections"),
        },
    },
    "positive_ai_news": {
        # New AI product announced that could create 5,000 jobs
        "description": "Company announces AI product creating 5,000 jobs",
        "archetype_impacts": {
            0: ArchetypeImpact(0.6, 0.1, 0.7, "Excited about new opportunities"),
            1: ArchetypeImpact(0.2, 0.3, 0.6, "Cautiously hopeful but worried about AI"),
            2: ArchetypeImpact(0.4, 0.1, 0.7, "Professionally interested in implications"),
            3: ArchetypeImpact(0.5, 0.2, 0.6, "Enthusiastically sharing the news"),
            4: ArchetypeImpact(0.2, 0.1, 0.5, "Questioning the job creation claims"),
            5: ArchetypeImpact(0.4, 0.2, 0.6, "Happy for potential positive impact"),
            6: ArchetypeImpact(0.1, 0.0, 0.3, "Barely registers the news"),
            7: ArchetypeImpact(0.3, 0.2, 0.7, "Advocating for responsible AI development"),
        },
    },
    "tax_increase": {
        # Government announces surprise tax increase affecting middle class
        "description": "Government announces surprise middle-class tax increase",
        "archetype_impacts": {
            0: ArchetypeImpact(-0.4, 0.3, 0.8, "Disappointed but accepting"),
            1: ArchetypeImpact(-0.6, 0.8, 0.9, "Very stressed about financial impact"),
            2: ArchetypeImpact(-0.5, 0.4, 0.9, "Analyzing personal financial impact"),
            3: ArchetypeImpact(-0.7, 0.5, 0.8, "Outraged and vocal about it"),
            4: ArchetypeImpact(-0.4, 0.2, 0.7, "Questioning the policy rationale"),
            5: ArchetypeImpact(-0.5, 0.5, 0.8, "Worried about community impact"),
            6: ArchetypeImpact(-0.3, 0.2, 0.6, "Passive acceptance"),
            7: ArchetypeImpact(-0.8, 0.6, 0.9, "Passionately opposing the policy"),
        },
    },
}


def get_example_event(event_key: str) -> dict[int, ArchetypeImpact]:
    """
    Get pre-defined archetype impacts for an example event.

    Args:
        event_key: Key from EXAMPLE_EVENTS

    Returns:
        Dict of archetype impacts

    Raises:
        KeyError: If event_key not found
    """
    if event_key not in EXAMPLE_EVENTS:
        raise KeyError(
            f"Unknown event: {event_key}. "
            f"Available: {list(EXAMPLE_EVENTS.keys())}"
        )

    return EXAMPLE_EVENTS[event_key]["archetype_impacts"]
