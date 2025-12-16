"""
Temporal Society Simulator - Main Entry Point

FastAPI application for the Temporal Society Simulator.
Provides REST API for running simulations with LLM-interpreted events.

Usage:
    # Start API server
    python main.py

    # Run CLI demo (no LLM required)
    python main.py --demo
"""

import os
import sys
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

import numpy as np

from api import router
from config import CORS_ORIGINS
from llm import LLMError, LLMRateLimitError
from simulation import (
    SimulationEngine,
    ArchetypeImpact,
    get_example_event,
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# =============================================================================
# FastAPI Application
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown events."""
    # Startup
    logger.info("Temporal Society Simulator API starting up...")

    # Check for API key
    if not os.getenv("OPENROUTER_API_KEY"):
        logger.warning(
            "OPENROUTER_API_KEY not set. "
            "Simulation endpoint will return 500 errors."
        )

    yield

    # Shutdown
    logger.info("Temporal Society Simulator API shutting down...")


app = FastAPI(
    title="Temporal Society Simulator",
    description=(
        "Continuous dynamical social simulation with temporal dynamics. "
        "Models how population sentiment evolves through events over time."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# =============================================================================
# Middleware
# =============================================================================


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# Exception Handlers
# =============================================================================


@app.exception_handler(LLMRateLimitError)
async def llm_rate_limit_handler(request: Request, exc: LLMRateLimitError):
    """Handle LLM rate limit errors."""
    logger.warning(f"LLM rate limited: {exc}")
    return JSONResponse(
        status_code=429,
        content={
            "detail": "LLM service rate limited. Please try again later.",
            "error_code": "LLM_RATE_LIMITED",
        },
    )


@app.exception_handler(LLMError)
async def llm_error_handler(request: Request, exc: LLMError):
    """Handle general LLM errors."""
    logger.error(f"LLM error: {exc}")
    return JSONResponse(
        status_code=503,
        content={
            "detail": f"LLM service error: {str(exc)}",
            "error_code": "LLM_ERROR",
        },
    )


@app.exception_handler(ValueError)
async def validation_error_handler(request: Request, exc: ValueError):
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=400,
        content={
            "detail": str(exc),
            "error_code": "VALIDATION_ERROR",
        },
    )


# =============================================================================
# Include Routes
# =============================================================================


app.include_router(router)


# =============================================================================
# CLI Demo (No LLM Required)
# =============================================================================


def demo_simulation():
    """
    Run a demonstration simulation showing temporal dynamics.

    This demonstrates the key innovation: the same Event B produces
    different results depending on when it occurs relative to Event A.
    """
    print("=" * 70)
    print("TEMPORAL SOCIETY SIMULATOR - Phase 1 Demo")
    print("=" * 70)
    print()

    # Create engine with fixed seed for reproducibility
    engine = SimulationEngine(n_agents=100, seed=42)

    print(f"Initialized simulation with {engine.n_agents} agents")
    print(f"Network has {engine.adjacency_matrix.sum() / 2:.0f} connections")
    print()

    # Get initial stats
    initial_stats = engine.get_population_stats()
    print("Initial Population State:")
    print(f"  Mean mood: {initial_stats['mood']['mean']:.3f}")
    print(f"  Mean stress: {initial_stats['stress']['mean']:.3f}")
    print(f"  Sentiment: {initial_stats['sentiment']}")
    print()

    # Define events using example templates
    event_a = get_example_event("tech_layoffs")
    event_b = get_example_event("positive_ai_news")

    # Run simulation with 14 days between events
    print("Running simulation: Tech Layoffs → 14 days → AI Job Creation")
    print("-" * 70)

    result = engine.run(
        event_a_impacts=event_a,
        event_b_impacts=event_b,
        days_between=14,
    )

    # Display results
    print()
    print("RESULTS:")
    print()

    print("After Event A (Tech Layoffs):")
    print(f"  Mean mood: {result.post_event_a_state.mean_mood:.3f}")
    print(f"  Mean stress: {result.post_event_a_state.mean_stress:.3f}")
    print(f"  Sentiment shift: {result.event_a_shift['direction']}")
    print(f"    Net positivity change: {result.event_a_shift['net_positivity_shift']:.3f}")
    print()

    print("After Event B (AI Jobs, 14 days later):")
    print(f"  Mean mood: {result.post_event_b_state.mean_mood:.3f}")
    print(f"  Mean stress: {result.post_event_b_state.mean_stress:.3f}")
    print(f"  Sentiment shift: {result.event_b_shift['direction']}")
    print(f"    Net positivity change: {result.event_b_shift['net_positivity_shift']:.3f}")
    print()

    print(f"Simulation completed in {result.simulation_time_ms:.1f}ms")
    print()

    # Demonstrate temporal dynamics by comparing different delays
    print("=" * 70)
    print("TEMPORAL DYNAMICS COMPARISON")
    print("=" * 70)
    print()
    print("Same events with different timing between them:")
    print()

    for days in [1, 7, 14, 30]:
        engine.reset()
        result = engine.run(
            event_a_impacts=event_a,
            event_b_impacts=event_b,
            days_between=days,
        )

        print(f"  {days:2d} days gap: "
              f"Final mood = {result.post_event_b_state.mean_mood:+.3f}, "
              f"Event B shift = {result.event_b_shift['net_positivity_shift']:+.3f}")

    print()
    print("Note: Different gaps produce different outcomes!")
    print("This demonstrates temporal dynamics that point-in-time simulators cannot capture.")


# =============================================================================
# Entry Point
# =============================================================================


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo_simulation()
    else:
        import uvicorn

        uvicorn.run(
            app,
            host="0.0.0.0",
            port=int(os.getenv("PORT", "8000")),
        )
