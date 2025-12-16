"""
Network influence propagation for mood contagion.

Implements the social contagion model where agents influence each other's
mood through network connections. Based on Fowler & Christakis's Framingham
study findings on happiness contagion.
"""

import numpy as np
from typing import Optional

from models.agent import Agent
from config import NETWORK_INFLUENCE_RATE


def propagate_influence(
    agents: list[Agent],
    adjacency_matrix: np.ndarray,
    dt: float = 1.0,
) -> None:
    """
    Propagate mood influence through the social network.

    Each agent's mood is pulled toward the weighted average of their
    neighbors' moods. The influence strength depends on:
    - Edge weight (connection strength in adjacency matrix)
    - Neighbor's influence score (charisma/reach)
    - Agent's susceptibility score (openness to influence)
    - Current stress level (high stress = asymmetric response)

    High stress causes agents to be:
    - MORE susceptible to negative influence (mood spirals)
    - LESS susceptible to positive influence (can't absorb good news)

    Args:
        agents: List of Agent instances (modified in-place)
        adjacency_matrix: Network adjacency matrix (n_agents × n_agents)
        dt: Time step for influence calculation
    """
    n = len(agents)

    if n == 0:
        return

    if adjacency_matrix.shape != (n, n):
        raise ValueError(
            f"Adjacency matrix shape {adjacency_matrix.shape} "
            f"doesn't match agent count {n}"
        )

    # Extract agent properties as numpy arrays for vectorized computation
    mood_vector = np.array([a.mood for a in agents])
    susceptibility = np.array([a.susceptibility for a in agents])
    influence = np.array([a.influence for a in agents])
    stress = np.array([a.stress for a in agents])

    # Compute weight matrix: W_ij = how much agent j influences agent i
    # W_ij = A_ij × influence_j × susceptibility_i
    # influence_j is broadcast across rows (all i's receive j's influence)
    # susceptibility_i is broadcast across columns (i's receptivity to all j's)
    W = adjacency_matrix * influence.reshape(1, -1) * susceptibility.reshape(-1, 1)

    # Normalize rows so each agent's incoming influence sums to 1
    # This ensures influence is proportional, not additive
    row_sums = W.sum(axis=1, keepdims=True)
    # Avoid division by zero for disconnected agents
    row_sums[row_sums == 0] = 1
    W_norm = W / row_sums

    # Compute weighted average of neighbor moods
    neighbor_mood = W_norm @ mood_vector

    # Base influence rate
    influence_rate = NETWORK_INFLUENCE_RATE * dt

    # Stress modulates influence asymmetrically
    # High stress: more influenced by negative neighbors, less by positive
    mood_diff = neighbor_mood - mood_vector

    # Calculate asymmetric multiplier based on stress
    # If neighbor mood < own mood (negative influence):
    #   multiplier = 1 + stress (up to 2x more susceptible)
    # If neighbor mood > own mood (positive influence):
    #   multiplier = 1 - 0.5 × stress (up to 50% less susceptible)
    stress_asymmetry = np.where(
        mood_diff < 0,
        1 + stress,           # More susceptible to negative
        1 - 0.5 * stress,     # Less susceptible to positive
    )

    # Compute mood change
    mood_delta = influence_rate * stress_asymmetry * mood_diff

    # Apply influence to each agent
    for i, agent in enumerate(agents):
        agent.mood = agent.mood + mood_delta[i]
        agent.clamp_mood()


def compute_network_mood_stats(
    agents: list[Agent],
    adjacency_matrix: np.ndarray,
) -> dict:
    """
    Compute statistics about mood distribution in the network.

    Args:
        agents: List of agents
        adjacency_matrix: Network adjacency matrix

    Returns:
        Dict with network mood statistics
    """
    n = len(agents)
    moods = np.array([a.mood for a in agents])
    centralities = np.array([a.network_position or 0.0 for a in agents])

    # Basic stats
    mean_mood = np.mean(moods)
    std_mood = np.std(moods)
    min_mood = np.min(moods)
    max_mood = np.max(moods)

    # Centrality-weighted mood (hub sentiment)
    if centralities.sum() > 0:
        hub_weighted_mood = np.average(moods, weights=centralities)
    else:
        hub_weighted_mood = mean_mood

    # Mood homophily: do connected agents have similar moods?
    # Compute average absolute mood difference for connected pairs
    connected_pairs = np.where(adjacency_matrix > 0)
    if len(connected_pairs[0]) > 0:
        mood_diffs = np.abs(moods[connected_pairs[0]] - moods[connected_pairs[1]])
        avg_neighbor_diff = np.mean(mood_diffs)
    else:
        avg_neighbor_diff = 0.0

    return {
        "mean_mood": float(mean_mood),
        "std_mood": float(std_mood),
        "min_mood": float(min_mood),
        "max_mood": float(max_mood),
        "hub_weighted_mood": float(hub_weighted_mood),
        "avg_neighbor_mood_diff": float(avg_neighbor_diff),
    }


def identify_mood_clusters(
    agents: list[Agent],
    adjacency_matrix: np.ndarray,
    mood_threshold: float = 0.3,
) -> dict[str, list[int]]:
    """
    Identify clusters of connected agents with similar moods.

    Args:
        agents: List of agents
        adjacency_matrix: Network adjacency matrix
        mood_threshold: Maximum mood difference for "similar" moods

    Returns:
        Dict with 'positive_clusters', 'negative_clusters', 'neutral_clusters'
        Each is a list of agent indices
    """
    n = len(agents)
    moods = np.array([a.mood for a in agents])

    # Categorize agents by mood
    positive_agents = set(np.where(moods > 0.2)[0])
    negative_agents = set(np.where(moods < -0.2)[0])
    neutral_agents = set(np.where((moods >= -0.2) & (moods <= 0.2))[0])

    # Find connected subgroups within each category
    def find_connected_in_group(agent_set: set) -> list[list[int]]:
        """Find connected components within a subset of agents."""
        remaining = agent_set.copy()
        clusters = []

        while remaining:
            # Start a new cluster with an arbitrary agent
            start = remaining.pop()
            cluster = {start}
            frontier = {start}

            # BFS to find connected agents in the group
            while frontier:
                new_frontier = set()
                for agent_idx in frontier:
                    # Find neighbors
                    neighbors = np.where(adjacency_matrix[agent_idx] > 0)[0]
                    for neighbor in neighbors:
                        if neighbor in remaining:
                            cluster.add(neighbor)
                            remaining.remove(neighbor)
                            new_frontier.add(neighbor)
                frontier = new_frontier

            clusters.append(sorted(cluster))

        return clusters

    return {
        "positive_clusters": find_connected_in_group(positive_agents),
        "negative_clusters": find_connected_in_group(negative_agents),
        "neutral_clusters": find_connected_in_group(neutral_agents),
    }
