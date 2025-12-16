"""
Main simulation engine orchestrating the temporal society simulation.

The SimulationEngine coordinates:
- Agent population initialization
- Network generation
- Event processing
- Inter-event time evolution
- State snapshots and history tracking
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Optional
import time

from models.agent import Agent
from models.archetype import generate_population
from models.network import generate_network, assign_network_positions
from config import (
    DEFAULT_N_AGENTS,
    DEFAULT_NETWORK_M,
    DAILY_EVENT_PROBABILITY,
    DAILY_EVENT_VALENCES,
    DAILY_EVENT_WEIGHTS,
    DAILY_EVENT_STRESS,
)
from simulation.dynamics import update_mood, update_stress, apply_resilience_trajectory
from simulation.network_influence import propagate_influence
from simulation.events import process_event, ArchetypeImpact


# =============================================================================
# Sentiment Analysis
# =============================================================================


def compute_sentiment_buckets(moods: list[float]) -> dict[str, float]:
    """
    Bucket moods into 5 sentiment categories.

    Categories:
    - very_negative: < -0.6
    - negative: [-0.6, -0.2)
    - neutral: [-0.2, 0.2)
    - positive: [0.2, 0.6)
    - very_positive: >= 0.6

    Args:
        moods: List of mood values

    Returns:
        Dict with category names and proportions
    """
    moods_array = np.array(moods)
    n = len(moods_array)

    if n == 0:
        return {
            "very_negative": 0.0,
            "negative": 0.0,
            "neutral": 0.0,
            "positive": 0.0,
            "very_positive": 0.0,
        }

    return {
        "very_negative": float(np.sum(moods_array < -0.6) / n),
        "negative": float(np.sum((moods_array >= -0.6) & (moods_array < -0.2)) / n),
        "neutral": float(np.sum((moods_array >= -0.2) & (moods_array < 0.2)) / n),
        "positive": float(np.sum((moods_array >= 0.2) & (moods_array < 0.6)) / n),
        "very_positive": float(np.sum(moods_array >= 0.6) / n),
    }


def compute_sentiment_shift(
    before: dict[str, float],
    after: dict[str, float],
) -> dict[str, float]:
    """
    Compute how sentiment distribution changed between two time points.

    Args:
        before: Sentiment distribution before
        after: Sentiment distribution after

    Returns:
        Dict with shift metrics:
        - net_positivity_shift: Change in (positive - negative)
        - polarization_shift: Change in extreme sentiments
        - direction: 'positive', 'negative', or 'neutral'
    """
    # Net positivity: (positive + very_positive) - (negative + very_negative)
    before_net = (before["positive"] + before["very_positive"]) - \
                 (before["negative"] + before["very_negative"])
    after_net = (after["positive"] + after["very_positive"]) - \
                (after["negative"] + after["very_negative"])

    net_shift = after_net - before_net

    # Polarization: proportion in extreme categories
    before_extreme = before["very_positive"] + before["very_negative"]
    after_extreme = after["very_positive"] + after["very_negative"]
    polarization_shift = after_extreme - before_extreme

    # Direction classification
    if net_shift > 0.05:
        direction = "positive"
    elif net_shift < -0.05:
        direction = "negative"
    else:
        direction = "neutral"

    return {
        "net_positivity_shift": net_shift,
        "polarization_shift": polarization_shift,
        "direction": direction,
    }


# =============================================================================
# State Snapshot
# =============================================================================


@dataclass
class StateSnapshot:
    """Captures the population state at a point in time."""

    day: int
    mean_mood: float
    mood_std: float
    mean_stress: float
    sentiment_distribution: dict[str, float]
    n_agents: int

    @classmethod
    def from_agents(cls, agents: list[Agent], day: int) -> "StateSnapshot":
        """Create snapshot from current agent states."""
        moods = [a.mood for a in agents]
        stresses = [a.stress for a in agents]

        return cls(
            day=day,
            mean_mood=float(np.mean(moods)),
            mood_std=float(np.std(moods)),
            mean_stress=float(np.mean(stresses)),
            sentiment_distribution=compute_sentiment_buckets(moods),
            n_agents=len(agents),
        )


# =============================================================================
# Simulation Result
# =============================================================================


@dataclass
class SimulationResult:
    """Complete results from a simulation run."""

    # Timeline data
    days: list[int] = field(default_factory=list)
    mean_mood: list[float] = field(default_factory=list)
    mood_std: list[float] = field(default_factory=list)
    mean_stress: list[float] = field(default_factory=list)
    sentiment_distributions: list[dict[str, float]] = field(default_factory=list)

    # Event markers
    events: list[dict] = field(default_factory=list)

    # Key snapshots
    initial_state: Optional[StateSnapshot] = None
    post_event_a_state: Optional[StateSnapshot] = None
    pre_event_b_state: Optional[StateSnapshot] = None
    post_event_b_state: Optional[StateSnapshot] = None

    # Sentiment shifts
    event_a_shift: Optional[dict] = None
    event_b_shift: Optional[dict] = None

    # Network visualization data
    agents_after_a: list[dict] = field(default_factory=list)
    agents_after_b: list[dict] = field(default_factory=list)
    edges: list[dict] = field(default_factory=list)
    hub_agent_ids: list[int] = field(default_factory=list)

    # Metadata
    n_agents: int = 0
    simulation_time_ms: float = 0.0

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "timeline": {
                "days": self.days,
                "mean_mood": self.mean_mood,
                "mood_std": self.mood_std,
                "mean_stress": self.mean_stress,
                "events": self.events,
            },
            "sentiment_after_a": {
                "distribution": self.post_event_a_state.sentiment_distribution
                if self.post_event_a_state
                else None,
                "metrics": {
                    "mean_mood": self.post_event_a_state.mean_mood
                    if self.post_event_a_state
                    else None,
                    "mean_stress": self.post_event_a_state.mean_stress
                    if self.post_event_a_state
                    else None,
                },
                "shift": self.event_a_shift,
            },
            "sentiment_after_b": {
                "distribution": self.post_event_b_state.sentiment_distribution
                if self.post_event_b_state
                else None,
                "metrics": {
                    "mean_mood": self.post_event_b_state.mean_mood
                    if self.post_event_b_state
                    else None,
                    "mean_stress": self.post_event_b_state.mean_stress
                    if self.post_event_b_state
                    else None,
                },
                "shift": self.event_b_shift,
            },
            "meta": {
                "n_agents": self.n_agents,
                "simulation_time_ms": self.simulation_time_ms,
            },
        }


# =============================================================================
# Simulation Engine
# =============================================================================


class SimulationEngine:
    """
    Main simulation orchestrator.

    Manages the agent population, network, and time evolution
    through events and inter-event periods.
    """

    def __init__(
        self,
        n_agents: int = DEFAULT_N_AGENTS,
        network_m: int = DEFAULT_NETWORK_M,
        seed: Optional[int] = None,
    ):
        """
        Initialize the simulation.

        Args:
            n_agents: Number of agents to simulate
            network_m: Edges per node in Barabasi-Albert network
            seed: Random seed for reproducibility
        """
        self.n_agents = n_agents
        self.network_m = network_m
        self.seed = seed

        # Initialize random generator
        self.rng = np.random.default_rng(seed)

        # Generate population
        self.agents = generate_population(n_agents, rng=self.rng)

        # Generate network
        self.adjacency_matrix, centrality = generate_network(
            n_agents, m=network_m, seed=seed
        )

        # Assign network positions to agents
        assign_network_positions(self.agents, centrality)

        # Track current simulation day
        self.current_day = 0

    def reset(self) -> None:
        """Reset the simulation to initial state."""
        self.rng = np.random.default_rng(self.seed)
        self.agents = generate_population(self.n_agents, rng=self.rng)

        self.adjacency_matrix, centrality = generate_network(
            self.n_agents, m=self.network_m, seed=self.seed
        )
        assign_network_positions(self.agents, centrality)

        self.current_day = 0

    def _capture_agent_states(self) -> list[dict]:
        """
        Capture current state of all agents for network visualization.

        Returns:
            List of agent state dictionaries
        """
        return [
            {
                "id": agent.id,
                "archetype": agent.archetype_name,
                "mood": float(agent.mood),
                "stress": float(agent.stress),
                "reference_point": float(agent.reference_point),
                "mood_baseline": float(agent.mood_baseline),
                "mood_volatility": float(agent.mood_volatility),
                "susceptibility": float(agent.susceptibility),
                "influence": float(agent.influence),
                "network_position": float(agent.network_position or 0.0),
                "resilience_type": agent.resilience_type,
            }
            for agent in self.agents
        ]

    def _get_edges(self) -> list[dict]:
        """
        Extract edges from adjacency matrix for visualization.

        Returns:
            List of edge dictionaries with source and target IDs
        """
        edges = []
        n = len(self.agents)
        for i in range(n):
            for j in range(i + 1, n):
                if self.adjacency_matrix[i, j] > 0:
                    edges.append({"source": i, "target": j})
        return edges

    def _get_hub_agent_ids(self, top_n: int = 5) -> list[int]:
        """
        Get IDs of top hub agents by network centrality.

        Args:
            top_n: Number of top hubs to return

        Returns:
            List of agent IDs
        """
        sorted_agents = sorted(
            self.agents,
            key=lambda a: a.network_position or 0,
            reverse=True,
        )
        return [a.id for a in sorted_agents[:top_n]]

    def _record_state(self, history: SimulationResult) -> None:
        """Record current state to history."""
        moods = [a.mood for a in self.agents]
        stresses = [a.stress for a in self.agents]

        history.days.append(self.current_day)
        history.mean_mood.append(float(np.mean(moods)))
        history.mood_std.append(float(np.std(moods)))
        history.mean_stress.append(float(np.mean(stresses)))
        history.sentiment_distributions.append(compute_sentiment_buckets(moods))

    def _apply_random_daily_events(self) -> None:
        """
        Apply small random life events to ~10% of agents.

        These add noise and realism to the simulation by simulating
        minor daily experiences.
        """
        for agent in self.agents:
            if self.rng.random() < DAILY_EVENT_PROBABILITY:
                # Select random valence
                valence = self.rng.choice(
                    DAILY_EVENT_VALENCES,
                    p=DAILY_EVENT_WEIGHTS,
                )

                # Apply mood change
                agent.mood = agent.mood + valence
                agent.clamp_mood()

                # Add stress for negative events
                if valence < 0:
                    agent.stress = agent.stress + DAILY_EVENT_STRESS
                    agent.clamp_stress()

    def simulate_days(self, n_days: int, history: SimulationResult) -> None:
        """
        Simulate daily evolution for n_days.

        Each day:
        1. Mood mean-reversion
        2. Stress recovery
        3. Resilience trajectory effects
        4. Network influence propagation
        5. Random daily events
        6. Record history

        Args:
            n_days: Number of days to simulate
            history: SimulationResult to append history to
        """
        for _ in range(n_days):
            self.current_day += 1

            for agent in self.agents:
                # 1. Mood mean-reversion (O-U process)
                update_mood(agent, dt=1.0, rng=self.rng)

                # 2. Stress recovery (no event stress)
                stress_penalty = update_stress(agent, event_stress_impact=0, dt=1.0)
                agent.mood = agent.mood + stress_penalty * 0.1
                agent.clamp_mood()

                # 3. Resilience trajectory effects
                if (
                    agent.last_major_impact is not None
                    and agent.days_since_major_event is not None
                ):
                    agent.days_since_major_event += 1
                    residual = apply_resilience_trajectory(
                        agent,
                        agent.days_since_major_event,
                        agent.last_major_impact,
                    )
                    # Residual impact continues to affect mood
                    agent.mood = agent.mood + 0.02 * residual
                    agent.clamp_mood()

            # 4. Daily network influence
            propagate_influence(self.agents, self.adjacency_matrix, dt=1.0)

            # 5. Random daily events
            self._apply_random_daily_events()

            # 6. Record history
            self._record_state(history)

    def run(
        self,
        event_a_impacts: dict[int, ArchetypeImpact],
        event_b_impacts: dict[int, ArchetypeImpact],
        days_between: int,
    ) -> SimulationResult:
        """
        Run the full simulation with two events.

        Simulation flow:
        1. Record initial state
        2. Process Event A
        3. Record post-A snapshot
        4. Simulate inter-event days
        5. Record pre-B snapshot
        6. Process Event B
        7. Record post-B snapshot
        8. Return complete results

        Args:
            event_a_impacts: Archetype impacts for Event A
            event_b_impacts: Archetype impacts for Event B
            days_between: Days between Event A and Event B

        Returns:
            SimulationResult with complete timeline and snapshots
        """
        start_time = time.time()

        result = SimulationResult(n_agents=self.n_agents)

        # 1. Record initial state
        result.initial_state = StateSnapshot.from_agents(self.agents, self.current_day)
        self._record_state(result)

        # 2. Process Event A
        process_event(
            self.agents,
            event_a_impacts,
            self.adjacency_matrix,
            rng=self.rng,
        )
        result.events.append({
            "day": self.current_day,
            "type": "event_a",
            "label": "Event A",
        })

        # 3. Record post-A snapshot
        result.post_event_a_state = StateSnapshot.from_agents(
            self.agents, self.current_day
        )
        self._record_state(result)

        # Capture agent states after Event A for network visualization
        result.agents_after_a = self._capture_agent_states()

        # Compute Event A shift
        result.event_a_shift = compute_sentiment_shift(
            result.initial_state.sentiment_distribution,
            result.post_event_a_state.sentiment_distribution,
        )

        # 4. Simulate inter-event days
        if days_between > 0:
            self.simulate_days(days_between, result)

        # 5. Record pre-B snapshot
        result.pre_event_b_state = StateSnapshot.from_agents(
            self.agents, self.current_day
        )

        # 6. Process Event B
        process_event(
            self.agents,
            event_b_impacts,
            self.adjacency_matrix,
            rng=self.rng,
        )
        result.events.append({
            "day": self.current_day,
            "type": "event_b",
            "label": "Event B",
        })

        # 7. Record post-B snapshot
        result.post_event_b_state = StateSnapshot.from_agents(
            self.agents, self.current_day
        )
        self._record_state(result)

        # Capture agent states after Event B for network visualization
        result.agents_after_b = self._capture_agent_states()

        # Capture network edges and hub agents (static, only need once)
        result.edges = self._get_edges()
        result.hub_agent_ids = self._get_hub_agent_ids(top_n=5)

        # Compute Event B shift (relative to pre-B state)
        result.event_b_shift = compute_sentiment_shift(
            result.pre_event_b_state.sentiment_distribution,
            result.post_event_b_state.sentiment_distribution,
        )

        # Record timing
        result.simulation_time_ms = (time.time() - start_time) * 1000

        return result

    def get_agent_by_id(self, agent_id: int) -> Optional[Agent]:
        """Get an agent by ID."""
        for agent in self.agents:
            if agent.id == agent_id:
                return agent
        return None

    def get_agents_by_archetype(self, archetype: int) -> list[Agent]:
        """Get all agents of a specific archetype."""
        return [a for a in self.agents if a.archetype == archetype]

    def get_agents_by_mood_range(
        self,
        min_mood: float = -1.0,
        max_mood: float = 1.0,
    ) -> list[Agent]:
        """Get agents within a mood range."""
        return [a for a in self.agents if min_mood <= a.mood <= max_mood]

    def get_top_influencers(self, n: int = 5) -> list[Agent]:
        """Get the top N agents by network centrality."""
        sorted_agents = sorted(
            self.agents,
            key=lambda a: a.network_position or 0,
            reverse=True,
        )
        return sorted_agents[:n]

    def get_most_stressed(self, n: int = 5) -> list[Agent]:
        """Get the N most stressed agents."""
        sorted_agents = sorted(
            self.agents,
            key=lambda a: a.stress,
            reverse=True,
        )
        return sorted_agents[:n]

    def get_population_stats(self) -> dict:
        """Get current population statistics."""
        moods = [a.mood for a in self.agents]
        stresses = [a.stress for a in self.agents]
        ref_points = [a.reference_point for a in self.agents]

        return {
            "n_agents": len(self.agents),
            "current_day": self.current_day,
            "mood": {
                "mean": float(np.mean(moods)),
                "std": float(np.std(moods)),
                "min": float(np.min(moods)),
                "max": float(np.max(moods)),
            },
            "stress": {
                "mean": float(np.mean(stresses)),
                "std": float(np.std(stresses)),
                "min": float(np.min(stresses)),
                "max": float(np.max(stresses)),
            },
            "reference_point": {
                "mean": float(np.mean(ref_points)),
                "std": float(np.std(ref_points)),
            },
            "sentiment": compute_sentiment_buckets(moods),
        }
