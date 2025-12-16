"""
Agent state dataclass representing an individual in the simulation.

Each agent maintains a continuous state vector that evolves through time
according to behavioral economics principles.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Agent:
    """
    Represents an individual agent in the temporal society simulation.

    The state vector includes:
    - Mood parameters (current emotional valence and individual traits)
    - Reference point (prospect theory expectation anchor)
    - Stress (allostatic load)
    - Resilience characteristics
    - Network position and influence metrics
    """

    # ==========================================================================
    # Identity
    # ==========================================================================

    id: int
    archetype: int  # Index into ARCHETYPES (0-17)
    archetype_name: str

    # ==========================================================================
    # Mood Parameters
    # ==========================================================================

    # Current emotional valence: -1 (very negative) to +1 (very positive)
    mood: float

    # Individual set point that mood reverts toward (static trait)
    mood_baseline: float

    # How much mood swings in response to events [0, 1] (static trait)
    mood_volatility: float

    # Resistance to mood change / slowness of mean reversion [0, 1] (static trait)
    mood_inertia: float

    # ==========================================================================
    # Reference Point (Prospect Theory)
    # ==========================================================================

    # Current expectation anchor for evaluating new events
    reference_point: float

    # How fast reference point rises after gains
    ref_adapt_rate_gain: float

    # How fast reference point falls after losses (typically slower)
    ref_adapt_rate_loss: float

    # ==========================================================================
    # Stress / Allostatic Load
    # ==========================================================================

    # Accumulated stress level [0, 1]
    stress: float

    # Individual reactivity to stressful events (static trait)
    stress_sensitivity: float

    # Daily stress decay rate (static trait)
    stress_recovery: float

    # ==========================================================================
    # Resilience
    # ==========================================================================

    # Recovery pattern type: 'resilient', 'recovery', 'chronic', or 'delayed'
    resilience_type: str

    # ==========================================================================
    # Network Position
    # ==========================================================================

    # How much this agent is influenced by neighbors [0, 1]
    susceptibility: float

    # How much this agent influences neighbors [0, 1]
    influence: float

    # ==========================================================================
    # Optional Fields (must come after required fields in dataclass)
    # ==========================================================================

    # Days since last major event (for trajectory modeling)
    # None if no major event has occurred
    days_since_major_event: Optional[int] = None

    # Impact magnitude of last major event (for trajectory modeling)
    last_major_impact: Optional[float] = None

    # Eigenvector centrality score in the network [0, 1]
    # Set after network generation
    network_position: Optional[float] = None

    def __post_init__(self):
        """Validate agent state after initialization."""
        self._validate_bounds()

    def _validate_bounds(self):
        """Ensure all bounded parameters are within valid ranges."""
        # Mood bounds
        if not -1 <= self.mood <= 1:
            raise ValueError(f"mood must be in [-1, 1], got {self.mood}")
        if not -1 <= self.mood_baseline <= 1:
            raise ValueError(f"mood_baseline must be in [-1, 1], got {self.mood_baseline}")
        if not 0 <= self.mood_volatility <= 1:
            raise ValueError(f"mood_volatility must be in [0, 1], got {self.mood_volatility}")
        if not 0 <= self.mood_inertia <= 1:
            raise ValueError(f"mood_inertia must be in [0, 1], got {self.mood_inertia}")

        # Reference point bounds
        if not -1 <= self.reference_point <= 1:
            raise ValueError(f"reference_point must be in [-1, 1], got {self.reference_point}")

        # Stress bounds
        if not 0 <= self.stress <= 1:
            raise ValueError(f"stress must be in [0, 1], got {self.stress}")
        if not 0 <= self.stress_sensitivity <= 1:
            raise ValueError(f"stress_sensitivity must be in [0, 1], got {self.stress_sensitivity}")

        # Network bounds
        if not 0 <= self.susceptibility <= 1:
            raise ValueError(f"susceptibility must be in [0, 1], got {self.susceptibility}")
        if not 0 <= self.influence <= 1:
            raise ValueError(f"influence must be in [0, 1], got {self.influence}")

        # Resilience type validation
        valid_resilience_types = {"resilient", "recovery", "chronic", "delayed"}
        if self.resilience_type not in valid_resilience_types:
            raise ValueError(
                f"resilience_type must be one of {valid_resilience_types}, "
                f"got {self.resilience_type}"
            )

        # Archetype bounds (18 archetypes: 0-17)
        if not 0 <= self.archetype <= 17:
            raise ValueError(f"archetype must be in [0, 17], got {self.archetype}")

    def clamp_mood(self):
        """Ensure mood stays within [-1, 1] bounds."""
        if self.mood > 1:
            self.mood = 1.0
        elif self.mood < -1:
            self.mood = -1.0

    def clamp_stress(self):
        """Ensure stress stays within [0, 1] bounds."""
        if self.stress > 1:
            self.stress = 1.0
        elif self.stress < 0:
            self.stress = 0.0

    def clamp_reference_point(self):
        """Ensure reference_point stays within [-1, 1] bounds."""
        if self.reference_point > 1:
            self.reference_point = 1.0
        elif self.reference_point < -1:
            self.reference_point = -1.0

    def to_dict(self) -> dict:
        """Convert agent state to dictionary for serialization."""
        return {
            "id": self.id,
            "archetype": self.archetype,
            "archetype_name": self.archetype_name,
            "mood": self.mood,
            "mood_baseline": self.mood_baseline,
            "mood_volatility": self.mood_volatility,
            "mood_inertia": self.mood_inertia,
            "reference_point": self.reference_point,
            "ref_adapt_rate_gain": self.ref_adapt_rate_gain,
            "ref_adapt_rate_loss": self.ref_adapt_rate_loss,
            "stress": self.stress,
            "stress_sensitivity": self.stress_sensitivity,
            "stress_recovery": self.stress_recovery,
            "resilience_type": self.resilience_type,
            "days_since_major_event": self.days_since_major_event,
            "last_major_impact": self.last_major_impact,
            "susceptibility": self.susceptibility,
            "influence": self.influence,
            "network_position": self.network_position,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Agent":
        """Create agent from dictionary."""
        return cls(**data)
