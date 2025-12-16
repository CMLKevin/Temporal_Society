"""
API routes for the Temporal Society Simulator.

Provides endpoints for:
- POST /api/simulate - Run full simulation with two events
- GET /api/health - Health check endpoint
"""

import os
import time
import uuid
import logging
from typing import Optional

import numpy as np
from fastapi import APIRouter, Depends, HTTPException

from llm import (
    OpenRouterClient,
    CostTracker,
    interpret_event_for_archetypes,
    generate_interview_response,
    generate_sentiment_summary,
    select_interview_personas,
)
from simulation.engine import SimulationEngine
from simulation.events import process_event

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
    AgentState,
    NetworkEdge,
    NetworkData,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["simulation"])


# =============================================================================
# Dependencies
# =============================================================================


async def get_llm_client() -> OpenRouterClient:
    """
    Dependency to get configured LLM client.

    Reads API key from environment variable.

    Raises:
        HTTPException: If API key not configured
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENROUTER_API_KEY environment variable not configured",
        )
    return OpenRouterClient(api_key=api_key)


# =============================================================================
# Health Check
# =============================================================================


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
    }


# =============================================================================
# Simulation Endpoint
# =============================================================================


@router.post("/simulate", response_model=SimulationResponse)
async def run_simulation(
    request: SimulationRequest,
    client: OpenRouterClient = Depends(get_llm_client),
) -> SimulationResponse:
    """
    Run a full temporal society simulation with two events.

    This endpoint orchestrates the complete simulation flow:
    1. Interpret Event A for all 8 archetypes (8 LLM calls)
    2. Interpret Event B for all 8 archetypes (8 LLM calls)
    3. Run the mathematical simulation
    4. Generate interview responses after Event A (5 LLM calls)
    5. Generate interview responses after Event B (5 LLM calls)
    6. Generate sentiment summaries (2 LLM calls)

    Total: 28 LLM calls per simulation

    Args:
        request: Simulation parameters including events and configuration
        client: OpenRouter LLM client (injected)

    Returns:
        Complete simulation results including timeline, sentiments, and interviews
    """
    simulation_id = str(uuid.uuid4())
    cost_tracker = CostTracker()
    start_time = time.time()

    logger.info(f"Starting simulation {simulation_id}")

    # Get configuration
    config = request.config or SimulationConfig()
    rng = np.random.default_rng(config.random_seed)

    # Initialize simulation engine
    engine = SimulationEngine(
        n_agents=config.n_agents,
        network_m=config.network_m,
        seed=config.random_seed,
    )

    # =========================================================================
    # Phase 1: Interpret events for all archetypes (16 LLM calls)
    # =========================================================================

    logger.info("Phase 1: Interpreting events...")

    # Interpret Event A for all archetypes
    event_a_impacts = await interpret_event_for_archetypes(
        client=client,
        event_description=request.event_a,
        cost_tracker=cost_tracker,
    )

    # Interpret Event B for all archetypes
    event_b_impacts = await interpret_event_for_archetypes(
        client=client,
        event_description=request.event_b,
        cost_tracker=cost_tracker,
    )

    logger.info(f"Event interpretation complete. LLM calls so far: {cost_tracker.call_count}")

    # =========================================================================
    # Phase 2: Run simulation and capture intermediate state
    # =========================================================================

    logger.info("Phase 2: Running simulation...")

    # First, run partial simulation to capture moods after Event A
    # We need this for interview context
    process_event(
        engine.agents,
        event_a_impacts,
        engine.adjacency_matrix,
        rng=engine.rng,
    )
    moods_after_a = {a.id: a.mood for a in engine.agents}

    # Reset and run full simulation
    engine.reset()
    result = engine.run(
        event_a_impacts=event_a_impacts,
        event_b_impacts=event_b_impacts,
        days_between=request.days_between,
    )

    logger.info(f"Simulation complete. Days simulated: {result.days[-1] if result.days else 0}")

    # =========================================================================
    # Phase 3: Generate interviews after Event A (5 LLM calls)
    # =========================================================================

    logger.info("Phase 3: Generating post-Event A interviews...")

    # Need to set agents to their post-A state for interview selection
    # Since we've run the full simulation, we need to consider current state
    # represents post-B. For post-A interviews, we use the moods_after_a dict.

    # Select personas based on post-A state (use current agents but selection
    # criteria would ideally use post-A state - for simplicity, we select now)
    personas_a = select_interview_personas(engine.agents, n=5, rng=rng)

    interviews_after_a: list[InterviewResponse] = []
    for agent in personas_a:
        response_text = await generate_interview_response(
            client=client,
            agent=agent,
            event_a_description=request.event_a,
            interview_question=request.interview_question,
            mood_after_a=moods_after_a.get(agent.id, 0.0),
            cost_tracker=cost_tracker,
        )
        interviews_after_a.append(
            InterviewResponse(
                persona_id=agent.id,
                archetype=agent.archetype_name,
                mood=moods_after_a.get(agent.id, 0.0),
                stress=agent.stress,  # Using current stress as proxy
                response=response_text,
            )
        )

    logger.info(f"Post-A interviews complete. LLM calls so far: {cost_tracker.call_count}")

    # =========================================================================
    # Phase 4: Generate interviews after Event B (5 LLM calls)
    # =========================================================================

    logger.info("Phase 4: Generating post-Event B interviews...")

    personas_b = select_interview_personas(engine.agents, n=5, rng=rng)

    interviews_after_b: list[InterviewResponse] = []
    for agent in personas_b:
        response_text = await generate_interview_response(
            client=client,
            agent=agent,
            event_a_description=request.event_a,
            interview_question=request.interview_question,
            mood_after_a=moods_after_a.get(agent.id, 0.0),
            event_b_description=request.event_b,
            days_between=request.days_between,
            cost_tracker=cost_tracker,
        )
        interviews_after_b.append(
            InterviewResponse(
                persona_id=agent.id,
                archetype=agent.archetype_name,
                mood=agent.mood,
                stress=agent.stress,
                response=response_text,
            )
        )

    logger.info(f"Post-B interviews complete. LLM calls so far: {cost_tracker.call_count}")

    # =========================================================================
    # Phase 5: Generate sentiment summaries (2 LLM calls)
    # =========================================================================

    logger.info("Phase 5: Generating sentiment summaries...")

    # Summary for Event A
    summary_a = await generate_sentiment_summary(
        client=client,
        event_description=request.event_a,
        before_distribution=result.initial_state.sentiment_distribution,
        after_distribution=result.post_event_a_state.sentiment_distribution,
        before_metrics={
            "mean_mood": result.initial_state.mean_mood,
            "mean_stress": result.initial_state.mean_stress,
        },
        after_metrics={
            "mean_mood": result.post_event_a_state.mean_mood,
            "mean_stress": result.post_event_a_state.mean_stress,
        },
        shift_metrics=result.event_a_shift,
        cost_tracker=cost_tracker,
    )

    # Summary for Event B
    summary_b = await generate_sentiment_summary(
        client=client,
        event_description=request.event_b,
        before_distribution=result.pre_event_b_state.sentiment_distribution,
        after_distribution=result.post_event_b_state.sentiment_distribution,
        before_metrics={
            "mean_mood": result.pre_event_b_state.mean_mood,
            "mean_stress": result.pre_event_b_state.mean_stress,
        },
        after_metrics={
            "mean_mood": result.post_event_b_state.mean_mood,
            "mean_stress": result.post_event_b_state.mean_stress,
        },
        shift_metrics=result.event_b_shift,
        cost_tracker=cost_tracker,
    )

    logger.info(f"Summaries complete. Total LLM calls: {cost_tracker.call_count}")

    # =========================================================================
    # Build response
    # =========================================================================

    total_time_ms = (time.time() - start_time) * 1000

    response = SimulationResponse(
        simulation_id=simulation_id,
        timeline=TimelineData(
            days=result.days,
            mean_mood=result.mean_mood,
            mood_std=result.mood_std,
            mean_stress=result.mean_stress,
            events=[
                EventMarker(day=e["day"], type=e["type"], label=e["label"])
                for e in result.events
            ],
        ),
        sentiment_after_a=SentimentResult(
            distribution=SentimentDistribution(
                **result.post_event_a_state.sentiment_distribution
            ),
            summary=summary_a,
            metrics=SentimentMetrics(
                mean_mood=result.post_event_a_state.mean_mood,
                mean_stress=result.post_event_a_state.mean_stress,
                net_shift=result.event_a_shift.get("net_positivity_shift"),
                polarization=result.event_a_shift.get("polarization_shift"),
            ),
            shift=result.event_a_shift,
        ),
        sentiment_after_b=SentimentResult(
            distribution=SentimentDistribution(
                **result.post_event_b_state.sentiment_distribution
            ),
            summary=summary_b,
            metrics=SentimentMetrics(
                mean_mood=result.post_event_b_state.mean_mood,
                mean_stress=result.post_event_b_state.mean_stress,
                net_shift=result.event_b_shift.get("net_positivity_shift"),
                polarization=result.event_b_shift.get("polarization_shift"),
            ),
            shift=result.event_b_shift,
        ),
        interviews=InterviewResults(
            after_a=interviews_after_a,
            after_b=interviews_after_b,
        ),
        meta=SimulationMeta(
            total_llm_calls=cost_tracker.call_count,
            estimated_cost=cost_tracker.total_cost,
            simulation_time_ms=total_time_ms,
        ),
        network=NetworkData(
            agents_after_a=[AgentState(**a) for a in result.agents_after_a],
            agents_after_b=[AgentState(**a) for a in result.agents_after_b],
            edges=[NetworkEdge(**e) for e in result.edges],
            hub_agents=result.hub_agent_ids,
        ),
    )

    logger.info(
        f"Simulation {simulation_id} complete. "
        f"Time: {total_time_ms:.0f}ms, "
        f"Cost: ${cost_tracker.total_cost:.4f}"
    )

    return response
