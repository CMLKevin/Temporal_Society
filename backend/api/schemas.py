"""
Pydantic schemas for API request/response validation.

Defines all data models used in the simulation API:
- Request models for simulation input
- Response models for simulation output
- Error response models
"""

from typing import Optional
from pydantic import BaseModel, Field

from config import (
    MIN_EVENT_LENGTH,
    MAX_EVENT_LENGTH,
    MIN_QUESTION_LENGTH,
    MAX_QUESTION_LENGTH,
    MIN_DAYS_BETWEEN,
    MAX_DAYS_BETWEEN,
    DEFAULT_N_AGENTS,
    MAX_SIMULATION_AGENTS,
)


# =============================================================================
# Request Models
# =============================================================================


class SimulationConfig(BaseModel):
    """Optional configuration for simulation parameters."""

    n_agents: int = Field(
        default=DEFAULT_N_AGENTS,
        ge=10,
        le=MAX_SIMULATION_AGENTS,
        description="Number of agents in the simulation",
    )
    network_m: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of edges per new node in Barabasi-Albert network",
    )
    random_seed: Optional[int] = Field(
        default=None,
        description="Random seed for reproducibility",
    )


class SimulationRequest(BaseModel):
    """Request body for simulation endpoint."""

    event_a: str = Field(
        ...,
        min_length=MIN_EVENT_LENGTH,
        max_length=MAX_EVENT_LENGTH,
        description="Natural language description of the first event",
    )
    event_b: str = Field(
        ...,
        min_length=MIN_EVENT_LENGTH,
        max_length=MAX_EVENT_LENGTH,
        description="Natural language description of the second event",
    )
    days_between: int = Field(
        ...,
        ge=MIN_DAYS_BETWEEN,
        le=MAX_DAYS_BETWEEN,
        description="Number of days between Event A and Event B",
    )
    interview_question: str = Field(
        ...,
        min_length=MIN_QUESTION_LENGTH,
        max_length=MAX_QUESTION_LENGTH,
        description="Question to ask interview personas",
    )
    config: Optional[SimulationConfig] = Field(
        default=None,
        description="Optional simulation configuration",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "event_a": "A major tech company announces 10,000 layoffs affecting the local economy",
                    "event_b": "The same company announces a new AI product that could create 5,000 jobs",
                    "days_between": 14,
                    "interview_question": "How do you feel about the tech industry's future?",
                }
            ]
        }
    }


# =============================================================================
# Response Models
# =============================================================================


class SentimentDistribution(BaseModel):
    """Distribution of sentiment across the population."""

    very_negative: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction with mood < -0.6"
    )
    negative: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction with mood in [-0.6, -0.2)"
    )
    neutral: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction with mood in [-0.2, 0.2)"
    )
    positive: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction with mood in [0.2, 0.6)"
    )
    very_positive: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction with mood >= 0.6"
    )


class SentimentMetrics(BaseModel):
    """Aggregate sentiment metrics."""

    mean_mood: float = Field(..., description="Average mood across all agents")
    mean_stress: float = Field(..., description="Average stress across all agents")
    net_shift: Optional[float] = Field(
        default=None, description="Net change in positivity"
    )
    polarization: Optional[float] = Field(
        default=None, description="Mood variance (polarization metric)"
    )


class SentimentResult(BaseModel):
    """Complete sentiment analysis result for a point in time."""

    distribution: SentimentDistribution
    summary: str = Field(..., description="LLM-generated summary of sentiment shift")
    metrics: SentimentMetrics
    shift: Optional[dict] = Field(
        default=None, description="Shift metrics from previous state"
    )


class EventMarker(BaseModel):
    """Marker for an event on the timeline."""

    day: int = Field(..., ge=0, description="Day of the event")
    type: str = Field(..., description="Event type (e.g., 'event_a', 'event_b')")
    label: str = Field(..., description="Display label for the event")


class TimelineData(BaseModel):
    """Time series data for visualization."""

    days: list[int] = Field(..., description="Day indices")
    mean_mood: list[float] = Field(..., description="Mean mood per day")
    mood_std: list[float] = Field(..., description="Mood standard deviation per day")
    mean_stress: list[float] = Field(..., description="Mean stress per day")
    events: list[EventMarker] = Field(..., description="Event markers")


class InterviewResponse(BaseModel):
    """Single interview response from a persona."""

    persona_id: int = Field(..., description="Agent ID")
    archetype: str = Field(..., description="Archetype name")
    mood: float = Field(..., description="Agent's current mood")
    stress: float = Field(..., description="Agent's current stress")
    response: str = Field(..., description="Interview response text")


class InterviewResults(BaseModel):
    """Collection of interview responses."""

    after_a: list[InterviewResponse] = Field(
        ..., description="Interviews conducted after Event A"
    )
    after_b: list[InterviewResponse] = Field(
        ..., description="Interviews conducted after Event B"
    )


class SimulationMeta(BaseModel):
    """Metadata about the simulation run."""

    total_llm_calls: int = Field(..., description="Total LLM API calls made")
    estimated_cost: float = Field(..., description="Estimated cost in USD")
    simulation_time_ms: float = Field(..., description="Total simulation time in ms")


# =============================================================================
# Network Visualization Models (defined before SimulationResponse)
# =============================================================================


class AgentState(BaseModel):
    """Individual agent state for visualization."""

    id: int = Field(..., description="Agent ID")
    archetype: str = Field(..., description="Archetype name")
    mood: float = Field(..., ge=-1.0, le=1.0, description="Current mood [-1, 1]")
    stress: float = Field(..., ge=0.0, le=1.0, description="Current stress [0, 1]")
    reference_point: float = Field(
        ..., ge=-1.0, le=1.0, description="Reference point for prospect theory"
    )
    mood_baseline: float = Field(
        ..., ge=-1.0, le=1.0, description="Mood baseline for mean reversion"
    )
    mood_volatility: float = Field(
        ..., ge=0.0, le=1.0, description="Response amplitude to events"
    )
    susceptibility: float = Field(
        ..., ge=0.0, le=1.0, description="Influence from network neighbors"
    )
    influence: float = Field(
        ..., ge=0.0, le=1.0, description="Influence on network neighbors"
    )
    network_position: float = Field(
        ..., ge=0.0, le=1.0, description="Eigenvector centrality in network"
    )
    resilience_type: str = Field(
        ..., description="Resilience pattern: resilient, recovery, chronic, or delayed"
    )


class NetworkEdge(BaseModel):
    """Edge in the network graph."""

    source: int = Field(..., description="Source agent ID")
    target: int = Field(..., description="Target agent ID")


class NetworkData(BaseModel):
    """Complete network data for visualization."""

    agents_after_a: list[AgentState] = Field(
        ..., description="Agent states immediately after Event A"
    )
    agents_after_b: list[AgentState] = Field(
        ..., description="Agent states immediately after Event B"
    )
    edges: list[NetworkEdge] = Field(..., description="Network connections")
    hub_agents: list[int] = Field(..., description="IDs of hub agents (top centrality)")


# =============================================================================
# Main Response Model (NetworkData must be defined above)
# =============================================================================


class SimulationResponse(BaseModel):
    """Complete response from simulation endpoint."""

    simulation_id: str = Field(..., description="Unique simulation identifier")
    timeline: TimelineData = Field(..., description="Time series visualization data")
    sentiment_after_a: SentimentResult = Field(
        ..., description="Sentiment analysis after Event A"
    )
    sentiment_after_b: SentimentResult = Field(
        ..., description="Sentiment analysis after Event B"
    )
    interviews: InterviewResults = Field(..., description="Interview responses")
    meta: SimulationMeta = Field(..., description="Simulation metadata")
    network: Optional[NetworkData] = Field(
        default=None, description="Network visualization data with agent states"
    )


# =============================================================================
# Error Models
# =============================================================================


class ErrorResponse(BaseModel):
    """Error response model."""

    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(
        default=None, description="Machine-readable error code"
    )
