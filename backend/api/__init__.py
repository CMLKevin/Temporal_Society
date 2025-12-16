"""
API layer for the Temporal Society Simulator.

Provides FastAPI routes and Pydantic schemas for:
- Simulation orchestration endpoint
- Request/response validation
- Error handling
"""

from .routes import router
from .schemas import (
    SimulationRequest,
    SimulationResponse,
    SimulationConfig,
    SentimentDistribution,
    SentimentMetrics,
    SentimentResult,
    TimelineData,
    EventMarker,
    InterviewResponse,
    InterviewResults,
    SimulationMeta,
    ErrorResponse,
)

__all__ = [
    "router",
    "SimulationRequest",
    "SimulationResponse",
    "SimulationConfig",
    "SentimentDistribution",
    "SentimentMetrics",
    "SentimentResult",
    "TimelineData",
    "EventMarker",
    "InterviewResponse",
    "InterviewResults",
    "SimulationMeta",
    "ErrorResponse",
]
