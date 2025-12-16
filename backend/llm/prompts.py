"""
Prompt templates for LLM interactions.

Provides templates for:
1. Event interpretation (archetype-specific reactions)
2. Interview response generation
3. Sentiment summary generation
"""

from typing import Optional

from models.agent import Agent
from models.archetype import ARCHETYPES


# =============================================================================
# System Prompts
# =============================================================================

SYSTEM_PROMPT_EVENT_INTERPRETATION = """You are a behavioral psychologist simulating how different personality types react to news events.

Your task is to predict how a specific archetype would emotionally respond to a given event. Be realistic and nuanced - different personality types genuinely experience events differently based on their traits, concerns, and worldview.

Always respond with valid JSON containing exactly these fields:
- valence: How positive/negative the event feels to this archetype (-1.0 to +1.0)
- stress: How much stress/anxiety this event causes (0.0 to 1.0)
- relevance: How relevant this event is to their daily life (0.0 to 1.0)
- reasoning: One sentence explaining your assessment"""

SYSTEM_PROMPT_INTERVIEW = """You are a method actor deeply inhabiting a specific character for a research interview.

Your character has a distinct personality type, current emotional state, and recent experiences that shape their perspective. Respond authentically as this person would - don't be artificially balanced or diplomatic if your character wouldn't be.

Keep responses natural and conversational, 2-4 sentences. Let your character's personality and current mood shine through."""

SYSTEM_PROMPT_SENTIMENT_SUMMARY = """You are a social analyst summarizing how a population's collective sentiment changed after a significant event.

Provide a clear, data-driven summary in 2-3 sentences. Highlight the most notable changes and any interesting patterns like polarization, stress accumulation, or asymmetric effects across the population.

Be specific with numbers where meaningful. Write in an objective, analytical tone."""


# =============================================================================
# Event Interpretation Prompts
# =============================================================================


def build_event_interpretation_prompt(
    archetype_id: int,
    event_description: str,
) -> list[dict]:
    """
    Build prompt for interpreting an event from an archetype's perspective.

    Args:
        archetype_id: ID of the archetype (0-7)
        event_description: Natural language description of the event

    Returns:
        List of message dicts for the API call
    """
    arch = ARCHETYPES[archetype_id]

    # Build archetype profile
    archetype_profile = f"""ARCHETYPE: {arch['name']}
DESCRIPTION: {arch['description']}

BEHAVIORAL TRAITS:
- Baseline mood: {'positive' if arch['mood_baseline'] > 0.1 else 'negative' if arch['mood_baseline'] < -0.1 else 'neutral'}
- Emotional volatility: {'high' if arch['volatility'] > 0.5 else 'low' if arch['volatility'] < 0.3 else 'moderate'}
- Stress sensitivity: {'high' if arch['stress_sensitivity'] > 0.6 else 'low' if arch['stress_sensitivity'] < 0.4 else 'moderate'}
- Social influence: {'highly influential' if arch['influence'] > 0.7 else 'low influence' if arch['influence'] < 0.3 else 'moderate influence'}
- Susceptibility to others: {'highly susceptible' if arch['susceptibility'] > 0.6 else 'resistant' if arch['susceptibility'] < 0.3 else 'moderate'}"""

    user_content = f"""{archetype_profile}

EVENT: {event_description}

Rate this archetype's likely reaction on three dimensions:

1. VALENCE: How positive/negative does this event feel to them?
   Scale: -1.0 (extremely negative) to +1.0 (extremely positive)

2. STRESS: How much stress/anxiety does this event cause?
   Scale: 0.0 (none) to 1.0 (extreme)

3. RELEVANCE: How much does this event matter to their daily life?
   Scale: 0.0 (irrelevant) to 1.0 (highly relevant)

Respond ONLY with a JSON object:
{{"valence": X.XX, "stress": X.XX, "relevance": X.XX, "reasoning": "one sentence"}}"""

    return [
        {"role": "system", "content": SYSTEM_PROMPT_EVENT_INTERPRETATION},
        {"role": "user", "content": user_content},
    ]


# =============================================================================
# Interview Response Prompts
# =============================================================================


def _mood_description(mood: float) -> str:
    """Convert mood value to natural language description."""
    if mood >= 0.6:
        return "very positive and optimistic"
    elif mood >= 0.2:
        return "generally positive"
    elif mood >= -0.2:
        return "neutral, neither particularly happy nor unhappy"
    elif mood >= -0.6:
        return "somewhat negative and discouraged"
    else:
        return "very negative and distressed"


def _stress_description(stress: float) -> str:
    """Convert stress value to natural language description."""
    if stress >= 0.7:
        return "extremely stressed and overwhelmed"
    elif stress >= 0.5:
        return "quite stressed"
    elif stress >= 0.3:
        return "moderately stressed"
    else:
        return "relatively calm and unstressed"


def _network_description(network_position: Optional[float]) -> str:
    """Convert network position to natural language description."""
    if network_position is None:
        return "average social connectivity"

    if network_position >= 0.7:
        return "highly connected social hub with many relationships"
    elif network_position >= 0.4:
        return "moderately connected with a decent social network"
    else:
        return "relatively isolated with few social connections"


def build_interview_prompt(
    agent: Agent,
    event_a_description: str,
    event_b_description: Optional[str],
    days_between: Optional[int],
    mood_after_a: float,
    interview_question: str,
) -> list[dict]:
    """
    Build prompt for generating an interview response.

    Args:
        agent: The agent being interviewed
        event_a_description: Description of the first event
        event_b_description: Description of second event (if occurred)
        days_between: Days between events (if Event B occurred)
        mood_after_a: Agent's mood immediately after Event A
        interview_question: The question to ask

    Returns:
        List of message dicts for the API call
    """
    # Build persona profile
    persona_profile = f"""PERSONA PROFILE:
- Type: {agent.archetype_name}
- Current Mood: {_mood_description(agent.mood)} (internal value: {agent.mood:.2f})
- Stress Level: {_stress_description(agent.stress)} (internal value: {agent.stress:.2f})
- Social Position: {_network_description(agent.network_position)}"""

    # Build context
    if event_b_description and days_between is not None:
        context = f"""RECENT EVENTS:
They first experienced: {event_a_description}
Their mood after this event: {_mood_description(mood_after_a)}

Then, {days_between} days later: {event_b_description}
Their current mood: {_mood_description(agent.mood)}

EMOTIONAL JOURNEY:
- Started at mood {mood_after_a:.2f} after the first event
- Now at mood {agent.mood:.2f} after the second event
- {'Improved' if agent.mood > mood_after_a else 'Declined' if agent.mood < mood_after_a else 'Unchanged'} over this period"""
    else:
        context = f"""RECENT EVENTS:
They recently experienced: {event_a_description}
Their current mood: {_mood_description(agent.mood)}"""

    user_content = f"""{persona_profile}

{context}

INTERVIEW QUESTION:
"{interview_question}"

Respond AS this person would, in 2-4 sentences. Reflect their current emotional state, their personality type, and how recent events have shaped their perspective. Be authentic to their archetype - don't be artificially balanced."""

    return [
        {"role": "system", "content": SYSTEM_PROMPT_INTERVIEW},
        {"role": "user", "content": user_content},
    ]


# =============================================================================
# Sentiment Summary Prompts
# =============================================================================


def build_sentiment_summary_prompt(
    event_description: str,
    before_distribution: dict[str, float],
    after_distribution: dict[str, float],
    before_metrics: dict[str, float],
    after_metrics: dict[str, float],
    shift_metrics: dict[str, float],
) -> list[dict]:
    """
    Build prompt for generating a sentiment summary.

    Args:
        event_description: Description of the event
        before_distribution: Sentiment distribution before event
        after_distribution: Sentiment distribution after event
        before_metrics: Mean mood and stress before
        after_metrics: Mean mood and stress after
        shift_metrics: Net positivity and polarization shifts

    Returns:
        List of message dicts for the API call
    """
    # Format percentages
    def fmt_dist(d: dict[str, float]) -> str:
        return f"""  - Very Negative: {d['very_negative']*100:.1f}%
  - Negative: {d['negative']*100:.1f}%
  - Neutral: {d['neutral']*100:.1f}%
  - Positive: {d['positive']*100:.1f}%
  - Very Positive: {d['very_positive']*100:.1f}%"""

    user_content = f"""EVENT: {event_description}

BEFORE EVENT:
{fmt_dist(before_distribution)}
  - Average Mood: {before_metrics['mean_mood']:.3f}
  - Average Stress: {before_metrics['mean_stress']:.3f}

AFTER EVENT:
{fmt_dist(after_distribution)}
  - Average Mood: {after_metrics['mean_mood']:.3f}
  - Average Stress: {after_metrics['mean_stress']:.3f}

KEY SHIFTS:
- Net Positivity Change: {shift_metrics['net_positivity_shift']:+.3f}
- Polarization Change: {shift_metrics['polarization_shift']:+.3f}
- Direction: {shift_metrics['direction']}

Write a 2-3 sentence summary describing how the population's sentiment shifted. Note any interesting patterns like polarization, stress accumulation, or asymmetric effects. Be specific with numbers where meaningful."""

    return [
        {"role": "system", "content": SYSTEM_PROMPT_SENTIMENT_SUMMARY},
        {"role": "user", "content": user_content},
    ]
