"""
Network generation using Barabasi-Albert scale-free model.

Scale-free networks exhibit power-law degree distribution, meaning a few
"hub" nodes have many connections while most nodes have few. This models
real social networks where influencers have disproportionate reach.
"""

import numpy as np
import networkx as nx
from typing import Optional

from .agent import Agent


def generate_network(
    n_agents: int,
    m: int = 3,
    seed: Optional[int] = None,
) -> tuple[np.ndarray, dict[int, float]]:
    """
    Generate a Barabasi-Albert scale-free network.

    The BA model grows a network by adding new nodes that preferentially
    attach to existing high-degree nodes ("rich get richer").

    Args:
        n_agents: Number of nodes in the network
        m: Number of edges each new node creates (controls density)
        seed: Random seed for reproducibility

    Returns:
        Tuple of:
        - adjacency_matrix: np.ndarray of shape (n_agents, n_agents)
        - centrality: dict mapping node index to normalized centrality [0, 1]
    """
    if n_agents < m + 1:
        raise ValueError(f"n_agents ({n_agents}) must be >= m + 1 ({m + 1})")

    # Generate the graph
    G = nx.barabasi_albert_graph(n_agents, m, seed=seed)

    # Compute eigenvector centrality
    # This measures influence: high centrality = connected to other central nodes
    try:
        centrality = nx.eigenvector_centrality(G, max_iter=1000, tol=1e-6)
    except nx.PowerIterationFailedConvergence:
        # Fall back to degree centrality if eigenvector fails
        centrality = nx.degree_centrality(G)

    # Normalize to [0, 1]
    if centrality:
        max_cent = max(centrality.values())
        if max_cent > 0:
            centrality = {k: v / max_cent for k, v in centrality.items()}

    # Convert to numpy adjacency matrix
    adjacency_matrix = nx.to_numpy_array(G)

    return adjacency_matrix, centrality


def assign_network_positions(
    agents: list[Agent],
    centrality: dict[int, float],
) -> None:
    """
    Assign network centrality scores to agents.

    Modifies agents in-place.

    Args:
        agents: List of Agent instances
        centrality: Dict mapping agent index to centrality score
    """
    for i, agent in enumerate(agents):
        agent.network_position = centrality.get(i, 0.0)


def get_network_stats(adjacency_matrix: np.ndarray) -> dict:
    """
    Compute summary statistics for the network.

    Args:
        adjacency_matrix: Network adjacency matrix

    Returns:
        Dict with network statistics
    """
    G = nx.from_numpy_array(adjacency_matrix)

    # Degree statistics
    degrees = [d for _, d in G.degree()]
    mean_degree = np.mean(degrees)
    max_degree = max(degrees)
    min_degree = min(degrees)

    # Clustering coefficient (local clustering)
    clustering = nx.average_clustering(G)

    # Connected components
    n_components = nx.number_connected_components(G)

    # Diameter (if connected)
    if n_components == 1:
        diameter = nx.diameter(G)
    else:
        diameter = None

    return {
        "n_nodes": len(G.nodes()),
        "n_edges": len(G.edges()),
        "mean_degree": mean_degree,
        "max_degree": max_degree,
        "min_degree": min_degree,
        "clustering_coefficient": clustering,
        "n_connected_components": n_components,
        "diameter": diameter,
    }


def identify_hubs(
    agents: list[Agent],
    top_n: int = 5,
) -> list[Agent]:
    """
    Identify the top-N hub agents by network centrality.

    Args:
        agents: List of Agent instances with network_position set
        top_n: Number of top hubs to return

    Returns:
        List of top-N agents sorted by centrality (descending)
    """
    # Filter agents with network positions
    agents_with_pos = [a for a in agents if a.network_position is not None]

    # Sort by centrality descending
    sorted_agents = sorted(
        agents_with_pos,
        key=lambda a: a.network_position,
        reverse=True,
    )

    return sorted_agents[:top_n]


def get_neighbors(agent_id: int, adjacency_matrix: np.ndarray) -> list[int]:
    """
    Get the indices of an agent's network neighbors.

    Args:
        agent_id: Index of the agent
        adjacency_matrix: Network adjacency matrix

    Returns:
        List of neighbor indices
    """
    row = adjacency_matrix[agent_id]
    return list(np.where(row > 0)[0])
