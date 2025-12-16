"""
LLM integration layer for the Temporal Society Simulator.

This package provides:
- OpenRouter API client with retry logic
- Prompt templates for event interpretation, interviews, and summaries
- Response parsing and validation
- Cost tracking

Usage:
    from llm import (
        OpenRouterClient,
        CostTracker,
        interpret_event_for_archetypes,
        generate_interview_response,
        generate_sentiment_summary,
        select_interview_personas,
    )

Example:
    import asyncio
    from llm import OpenRouterClient, CostTracker, interpret_event_for_archetypes

    async def main():
        client = OpenRouterClient(api_key="your-key")
        tracker = CostTracker()

        impacts = await interpret_event_for_archetypes(
            client=client,
            event_description="Major tech company announces 10,000 layoffs",
            cost_tracker=tracker,
        )

        print(f"Total cost: ${tracker.total_cost:.4f}")

    asyncio.run(main())
"""

import asyncio
import logging
from typing import Optional

import numpy as np

from models.agent import Agent
from models.archetype import ARCHETYPES
from simulation.events import ArchetypeImpact

from config import (
    EVENT_INTERPRETATION_MAX_TOKENS,
    INTERVIEW_RESPONSE_MAX_TOKENS,
    SENTIMENT_SUMMARY_MAX_TOKENS,
)

from .client import (
    OpenRouterClient,
    CostTracker,
    LLMError,
    LLMAPIError,
    LLMRateLimitError,
    LLMTimeoutError,
)
from .prompts import (
    build_event_interpretation_prompt,
    build_interview_prompt,
    build_sentiment_summary_prompt,
)
from .parsers import (
    parse_event_interpretation,
    parse_interview_response,
    parse_sentiment_summary,
    get_fallback_event_interpretation,
    get_fallback_interview_response,
    get_fallback_sentiment_summary,
    ParseError,
    EventInterpretationResult,
)

# Re-export key classes
__all__ = [
    # Client
    "OpenRouterClient",
    "CostTracker",
    # Exceptions
    "LLMError",
    "LLMAPIError",
    "LLMRateLimitError",
    "LLMTimeoutError",
    "ParseError",
    # High-level functions
    "interpret_event_for_archetypes",
    "generate_interview_response",
    "generate_sentiment_summary",
    "select_interview_personas",
    # Data classes
    "EventInterpretationResult",
]

logger = logging.getLogger(__name__)


# =============================================================================
# Event Interpretation
# =============================================================================


async def interpret_event_for_archetype(
    client: OpenRouterClient,
    archetype_id: int,
    event_description: str,
    cost_tracker: Optional[CostTracker] = None,
) -> ArchetypeImpact:
    """
    Interpret an event from a single archetype's perspective.

    Args:
        client: OpenRouter client
        archetype_id: Archetype ID (0-7)
        event_description: Natural language event description
        cost_tracker: Optional cost tracker

    Returns:
        ArchetypeImpact for this archetype
    """
    prompt = build_event_interpretation_prompt(archetype_id, event_description)

    try:
        response, _, _ = await client.complete(
            messages=prompt,
            max_tokens=EVENT_INTERPRETATION_MAX_TOKENS,
            cost_tracker=cost_tracker,
            prompt_type=f"event_interpretation_{archetype_id}",
        )

        result = parse_event_interpretation(response)

        return ArchetypeImpact(
            valence=result.valence,
            stress=result.stress,
            relevance=result.relevance,
            reasoning=result.reasoning,
        )

    except (LLMError, ParseError) as e:
        logger.warning(
            f"Failed to interpret event for archetype {archetype_id}: {e}. "
            "Using fallback."
        )
        fallback = get_fallback_event_interpretation(archetype_id)
        return ArchetypeImpact(
            valence=fallback.valence,
            stress=fallback.stress,
            relevance=fallback.relevance,
            reasoning=fallback.reasoning,
        )


async def interpret_event_for_archetypes(
    client: OpenRouterClient,
    event_description: str,
    cost_tracker: Optional[CostTracker] = None,
    concurrency: int = 4,
) -> dict[int, ArchetypeImpact]:
    """
    Interpret an event from all 18 archetypes' perspectives.

    Makes concurrent API calls for efficiency.

    Args:
        client: OpenRouter client
        event_description: Natural language event description
        cost_tracker: Optional cost tracker
        concurrency: Max concurrent API calls

    Returns:
        Dict mapping archetype_id (0-17) to ArchetypeImpact
    """
    from models.archetype import NUM_ARCHETYPES

    semaphore = asyncio.Semaphore(concurrency)

    async def interpret_with_semaphore(arch_id: int) -> tuple[int, ArchetypeImpact]:
        async with semaphore:
            impact = await interpret_event_for_archetype(
                client=client,
                archetype_id=arch_id,
                event_description=event_description,
                cost_tracker=cost_tracker,
            )
            return arch_id, impact

    tasks = [interpret_with_semaphore(i) for i in range(NUM_ARCHETYPES)]
    results = await asyncio.gather(*tasks)

    return {arch_id: impact for arch_id, impact in results}


# =============================================================================
# Interview Response Generation
# =============================================================================


async def generate_interview_response(
    client: OpenRouterClient,
    agent: Agent,
    event_a_description: str,
    interview_question: str,
    mood_after_a: float,
    event_b_description: Optional[str] = None,
    days_between: Optional[int] = None,
    cost_tracker: Optional[CostTracker] = None,
) -> str:
    """
    Generate an interview response for an agent.

    Args:
        client: OpenRouter client
        agent: The agent to interview
        event_a_description: Description of Event A
        interview_question: Question to ask
        mood_after_a: Agent's mood after Event A
        event_b_description: Description of Event B (optional)
        days_between: Days between events (optional)
        cost_tracker: Optional cost tracker

    Returns:
        Interview response text
    """
    prompt = build_interview_prompt(
        agent=agent,
        event_a_description=event_a_description,
        event_b_description=event_b_description,
        days_between=days_between,
        mood_after_a=mood_after_a,
        interview_question=interview_question,
    )

    try:
        response, _, _ = await client.complete(
            messages=prompt,
            max_tokens=INTERVIEW_RESPONSE_MAX_TOKENS,
            cost_tracker=cost_tracker,
            prompt_type=f"interview_{agent.archetype_name}",
        )

        return parse_interview_response(response)

    except (LLMError, ParseError) as e:
        logger.warning(
            f"Failed to generate interview for agent {agent.id}: {e}. "
            "Using fallback."
        )
        return get_fallback_interview_response(agent.archetype_name)


async def generate_interview_responses(
    client: OpenRouterClient,
    agents: list[Agent],
    event_a_description: str,
    interview_question: str,
    moods_after_a: dict[int, float],
    event_b_description: Optional[str] = None,
    days_between: Optional[int] = None,
    cost_tracker: Optional[CostTracker] = None,
    concurrency: int = 4,
) -> dict[int, str]:
    """
    Generate interview responses for multiple agents.

    Args:
        client: OpenRouter client
        agents: List of agents to interview
        event_a_description: Description of Event A
        interview_question: Question to ask
        moods_after_a: Dict mapping agent_id to mood after Event A
        event_b_description: Description of Event B (optional)
        days_between: Days between events (optional)
        cost_tracker: Optional cost tracker
        concurrency: Max concurrent API calls

    Returns:
        Dict mapping agent_id to interview response
    """
    semaphore = asyncio.Semaphore(concurrency)

    async def interview_with_semaphore(agent: Agent) -> tuple[int, str]:
        async with semaphore:
            response = await generate_interview_response(
                client=client,
                agent=agent,
                event_a_description=event_a_description,
                interview_question=interview_question,
                mood_after_a=moods_after_a.get(agent.id, 0.0),
                event_b_description=event_b_description,
                days_between=days_between,
                cost_tracker=cost_tracker,
            )
            return agent.id, response

    tasks = [interview_with_semaphore(agent) for agent in agents]
    results = await asyncio.gather(*tasks)

    return {agent_id: response for agent_id, response in results}


# =============================================================================
# Sentiment Summary Generation
# =============================================================================


async def generate_sentiment_summary(
    client: OpenRouterClient,
    event_description: str,
    before_distribution: dict[str, float],
    after_distribution: dict[str, float],
    before_metrics: dict[str, float],
    after_metrics: dict[str, float],
    shift_metrics: dict[str, float],
    cost_tracker: Optional[CostTracker] = None,
) -> str:
    """
    Generate a sentiment summary for an event.

    Args:
        client: OpenRouter client
        event_description: Description of the event
        before_distribution: Sentiment distribution before event
        after_distribution: Sentiment distribution after event
        before_metrics: Mean mood/stress before (keys: mean_mood, mean_stress)
        after_metrics: Mean mood/stress after
        shift_metrics: Shift metrics (keys: net_positivity_shift, polarization_shift, direction)
        cost_tracker: Optional cost tracker

    Returns:
        Summary text (2-3 sentences)
    """
    prompt = build_sentiment_summary_prompt(
        event_description=event_description,
        before_distribution=before_distribution,
        after_distribution=after_distribution,
        before_metrics=before_metrics,
        after_metrics=after_metrics,
        shift_metrics=shift_metrics,
    )

    try:
        response, _, _ = await client.complete(
            messages=prompt,
            max_tokens=SENTIMENT_SUMMARY_MAX_TOKENS,
            cost_tracker=cost_tracker,
            prompt_type="sentiment_summary",
        )

        return parse_sentiment_summary(response)

    except (LLMError, ParseError) as e:
        logger.warning(f"Failed to generate sentiment summary: {e}. Using fallback.")
        return get_fallback_sentiment_summary(shift_metrics.get("direction", "neutral"))


# =============================================================================
# Interview Persona Selection
# =============================================================================


def select_interview_personas(
    agents: list[Agent],
    n: int = 5,
    rng: Optional[np.random.Generator] = None,
) -> list[Agent]:
    """
    Select representative personas for interviews.

    Selection strategy (from spec):
    1. Agent from most positive mood quintile
    2. Agent from most negative mood quintile
    3. Agent with highest stress
    4. Agent with highest network centrality (hub)
    5. Random agent from middle quintiles

    Args:
        agents: List of all agents
        n: Number of personas to select (default 5)
        rng: Random number generator

    Returns:
        List of selected agents
    """
    if rng is None:
        rng = np.random.default_rng()

    if len(agents) < n:
        return agents.copy()

    selected = []
    remaining_ids = {a.id for a in agents}

    def select_and_remove(agent: Agent) -> None:
        """Add agent to selected and remove from remaining."""
        if agent.id in remaining_ids:
            selected.append(agent)
            remaining_ids.remove(agent.id)

    # Sort by mood for quintile selection
    sorted_by_mood = sorted(agents, key=lambda a: a.mood)

    # 1. Most positive mood quintile (top 20%)
    top_quintile_idx = int(len(sorted_by_mood) * 0.8)
    top_quintile = sorted_by_mood[top_quintile_idx:]
    if top_quintile:
        select_and_remove(rng.choice(top_quintile))

    # 2. Most negative mood quintile (bottom 20%)
    bottom_quintile_idx = int(len(sorted_by_mood) * 0.2)
    bottom_quintile = sorted_by_mood[:bottom_quintile_idx]
    if bottom_quintile:
        candidate = rng.choice(bottom_quintile)
        if candidate.id in remaining_ids:
            select_and_remove(candidate)
        elif bottom_quintile:
            # Pick another from bottom quintile
            for a in bottom_quintile:
                if a.id in remaining_ids:
                    select_and_remove(a)
                    break

    # 3. Highest stress
    sorted_by_stress = sorted(agents, key=lambda a: a.stress, reverse=True)
    for a in sorted_by_stress:
        if a.id in remaining_ids:
            select_and_remove(a)
            break

    # 4. Highest network centrality (hub)
    sorted_by_centrality = sorted(
        agents,
        key=lambda a: a.network_position if a.network_position is not None else 0,
        reverse=True,
    )
    for a in sorted_by_centrality:
        if a.id in remaining_ids:
            select_and_remove(a)
            break

    # 5. Random from middle quintiles (20-80%)
    middle_start = int(len(sorted_by_mood) * 0.2)
    middle_end = int(len(sorted_by_mood) * 0.8)
    middle_quintiles = sorted_by_mood[middle_start:middle_end]
    middle_remaining = [a for a in middle_quintiles if a.id in remaining_ids]

    while len(selected) < n and middle_remaining:
        agent = rng.choice(middle_remaining)
        select_and_remove(agent)
        middle_remaining = [a for a in middle_remaining if a.id in remaining_ids]

    # If still need more, take any remaining
    all_remaining = [a for a in agents if a.id in remaining_ids]
    while len(selected) < n and all_remaining:
        agent = rng.choice(all_remaining)
        select_and_remove(agent)
        all_remaining = [a for a in all_remaining if a.id in remaining_ids]

    return selected


def get_interview_context(
    agent: Agent,
    mood_after_a: float,
) -> dict:
    """
    Build interview context dictionary for an agent.

    Args:
        agent: The agent
        mood_after_a: Mood value after Event A

    Returns:
        Dict with context for interview generation
    """
    return {
        "persona_id": agent.id,
        "archetype": agent.archetype_name,
        "mood": agent.mood,
        "mood_after_a": mood_after_a,
        "stress": agent.stress,
        "network_position": agent.network_position,
    }
