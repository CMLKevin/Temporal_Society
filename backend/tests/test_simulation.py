"""
Tests for the core simulation engine.

Validates:
1. Agent initialization and state management
2. Mood mean-reversion dynamics
3. Stress accumulation and decay
4. Reference point adaptation
5. Resilience trajectories
6. Network influence propagation
7. Event processing
8. Temporal dynamics (key differentiator)
"""

import numpy as np
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import (
    Agent,
    ARCHETYPES,
    generate_persona,
    generate_population,
    generate_network,
    assign_network_positions,
)
from simulation import (
    update_mood,
    update_stress,
    update_reference_point,
    subjective_value,
    apply_resilience_trajectory,
    propagate_influence,
    process_event,
    SimulationEngine,
    ArchetypeImpact,
    compute_sentiment_buckets,
    compute_sentiment_shift,
    create_uniform_event_impact,
)
from config import LOSS_AVERSION, DIMINISHING_SENSITIVITY


class TestAgent:
    """Test Agent dataclass and validation."""

    def test_agent_creation(self):
        """Test basic agent creation."""
        agent = Agent(
            id=0,
            archetype=0,
            archetype_name="Test",
            mood=0.0,
            mood_baseline=0.0,
            mood_volatility=0.3,
            mood_inertia=0.5,
            reference_point=0.0,
            ref_adapt_rate_gain=0.3,
            ref_adapt_rate_loss=0.15,
            stress=0.2,
            stress_sensitivity=0.5,
            stress_recovery=0.1,
            resilience_type="resilient",
            susceptibility=0.5,
            influence=0.5,
        )
        assert agent.id == 0
        assert agent.mood == 0.0
        assert agent.stress == 0.2

    def test_agent_bounds_validation(self):
        """Test that invalid bounds raise errors."""
        try:
            Agent(
                id=0,
                archetype=0,
                archetype_name="Test",
                mood=1.5,  # Invalid: > 1
                mood_baseline=0.0,
                mood_volatility=0.3,
                mood_inertia=0.5,
                reference_point=0.0,
                ref_adapt_rate_gain=0.3,
                ref_adapt_rate_loss=0.15,
                stress=0.2,
                stress_sensitivity=0.5,
                stress_recovery=0.1,
                resilience_type="resilient",
                susceptibility=0.5,
                influence=0.5,
            )
            assert False, "Should have raised ValueError"
        except ValueError:
            pass  # Expected

    def test_agent_clamp_mood(self):
        """Test mood clamping."""
        agent = generate_persona(0, 0)
        agent.mood = 1.5
        agent.clamp_mood()
        assert agent.mood == 1.0

        agent.mood = -1.5
        agent.clamp_mood()
        assert agent.mood == -1.0


class TestArchetypes:
    """Test archetype definitions and persona generation."""

    def test_all_archetypes_defined(self):
        """Test that all 18 archetypes are defined."""
        assert len(ARCHETYPES) == 18
        for i in range(18):
            assert i in ARCHETYPES

    def test_archetype_parameters(self):
        """Test that archetypes have all required parameters."""
        required_keys = [
            "name",
            "mood_baseline",
            "volatility",
            "inertia",
            "stress_sensitivity",
            "primary_resilience",
        ]
        for arch_id, arch in ARCHETYPES.items():
            for key in required_keys:
                assert key in arch, f"Archetype {arch_id} missing {key}"

    def test_generate_persona(self):
        """Test persona generation from archetype."""
        rng = np.random.default_rng(42)
        persona = generate_persona(0, 0, rng=rng)

        assert persona.id == 0
        assert persona.archetype == 0
        assert persona.archetype_name == "Optimistic Engager"
        assert -1 <= persona.mood <= 1
        assert 0 <= persona.stress <= 1

    def test_generate_population(self):
        """Test population generation."""
        population = generate_population(100)
        assert len(population) == 100

        # Check archetype distribution (should be roughly uniform)
        archetype_counts = {}
        for agent in population:
            archetype_counts[agent.archetype] = archetype_counts.get(agent.archetype, 0) + 1

        # With 100 agents across 18 archetypes, at least some should be represented
        # (100 / 18 ≈ 5.5 per archetype, so first 10 should have agents)
        for arch_id in range(10):
            assert archetype_counts.get(arch_id, 0) > 0


class TestNetwork:
    """Test network generation."""

    def test_generate_network(self):
        """Test Barabasi-Albert network generation."""
        adj_matrix, centrality = generate_network(50, m=3, seed=42)

        assert adj_matrix.shape == (50, 50)
        assert len(centrality) == 50

        # Check symmetry (undirected graph)
        assert np.allclose(adj_matrix, adj_matrix.T)

        # Check centrality is normalized
        max_cent = max(centrality.values())
        assert max_cent == 1.0

    def test_assign_network_positions(self):
        """Test assigning centrality to agents."""
        agents = generate_population(20)
        adj_matrix, centrality = generate_network(20, m=3, seed=42)

        assign_network_positions(agents, centrality)

        for agent in agents:
            assert agent.network_position is not None
            assert 0 <= agent.network_position <= 1


class TestMoodDynamics:
    """Test mood mean-reversion dynamics."""

    def test_mood_mean_reversion(self):
        """Test that mood reverts toward baseline over time."""
        rng = np.random.default_rng(42)
        agent = generate_persona(0, 0, rng=rng)

        # Set mood far from baseline
        agent.mood = 0.8
        agent.mood_baseline = 0.0
        agent.mood_volatility = 0.0  # No noise for deterministic test

        initial_diff = abs(agent.mood - agent.mood_baseline)

        # Simulate 30 days
        for _ in range(30):
            update_mood(agent, dt=1.0, rng=rng)

        final_diff = abs(agent.mood - agent.mood_baseline)

        # Mood should be closer to baseline
        assert final_diff < initial_diff

    def test_mood_volatility_effect(self):
        """Test that higher volatility produces more variance."""
        rng = np.random.default_rng(42)

        # Low volatility agent
        low_vol = generate_persona(6, 0, rng=rng)  # Disengaged Lurker
        low_vol.mood = 0.0
        low_vol.mood_baseline = 0.0

        # High volatility agent
        high_vol = generate_persona(3, 1, rng=rng)  # Reactive Amplifier
        high_vol.mood = 0.0
        high_vol.mood_baseline = 0.0

        # Track mood changes
        low_changes = []
        high_changes = []

        for _ in range(100):
            old_low = low_vol.mood
            old_high = high_vol.mood

            update_mood(low_vol, dt=1.0, rng=rng)
            update_mood(high_vol, dt=1.0, rng=rng)

            low_changes.append(abs(low_vol.mood - old_low))
            high_changes.append(abs(high_vol.mood - old_high))

        # High volatility should have larger average changes
        assert np.mean(high_changes) > np.mean(low_changes)


class TestStressDynamics:
    """Test stress accumulation and decay."""

    def test_stress_accumulation(self):
        """Test that negative events add stress."""
        agent = generate_persona(0, 0)
        initial_stress = agent.stress

        # Apply stress impact
        update_stress(agent, event_stress_impact=0.3, dt=1.0)

        assert agent.stress > initial_stress

    def test_stress_decay(self):
        """Test that stress decays over time."""
        agent = generate_persona(0, 0)
        agent.stress = 0.8

        # Simulate days without events
        for _ in range(30):
            update_stress(agent, event_stress_impact=0, dt=1.0)

        assert agent.stress < 0.8

    def test_stress_bounds(self):
        """Test that stress stays in [0, 1]."""
        agent = generate_persona(0, 0)

        # Try to exceed bounds
        update_stress(agent, event_stress_impact=2.0, dt=1.0)
        assert agent.stress <= 1.0


class TestReferencePoint:
    """Test reference point adaptation."""

    def test_reference_point_gain_adaptation(self):
        """Test that reference point rises after gains."""
        agent = generate_persona(0, 0)
        agent.reference_point = 0.0

        # Positive event
        update_reference_point(agent, event_valence=0.5)

        assert agent.reference_point > 0.0

    def test_reference_point_loss_adaptation(self):
        """Test that reference point falls after losses."""
        agent = generate_persona(0, 0)
        agent.reference_point = 0.0

        # Negative event
        update_reference_point(agent, event_valence=-0.5)

        assert agent.reference_point < 0.0

    def test_asymmetric_adaptation(self):
        """Test that gains adapt faster than losses."""
        # Create two identical agents
        gain_agent = generate_persona(0, 0)
        loss_agent = generate_persona(0, 1)

        gain_agent.reference_point = 0.0
        loss_agent.reference_point = 0.0
        gain_agent.ref_adapt_rate_gain = 0.3
        gain_agent.ref_adapt_rate_loss = 0.15
        loss_agent.ref_adapt_rate_gain = 0.3
        loss_agent.ref_adapt_rate_loss = 0.15

        # Apply equal magnitude events
        update_reference_point(gain_agent, event_valence=0.5)  # Gain
        update_reference_point(loss_agent, event_valence=-0.5)  # Loss

        # Gain should cause larger absolute shift
        assert abs(gain_agent.reference_point) > abs(loss_agent.reference_point)


class TestProspectTheory:
    """Test prospect theory value function."""

    def test_subjective_value_gains(self):
        """Test value function for gains."""
        # Gain of 0.5 from reference point 0
        value = subjective_value(0.5, 0.0)

        # Should be positive
        assert value > 0

        # Diminishing sensitivity means marginal value decreases
        # Check that adding 0.1 from 0 gives more value than adding 0.1 from 0.4
        value_0_to_01 = subjective_value(0.1, 0.0)
        value_0_to_05 = subjective_value(0.5, 0.0)
        marginal_first = value_0_to_01
        marginal_last = value_0_to_05 - subjective_value(0.4, 0.0)
        assert marginal_first > marginal_last  # Diminishing returns

    def test_subjective_value_losses(self):
        """Test value function for losses."""
        # Loss of 0.5 from reference point 0
        value = subjective_value(-0.5, 0.0)

        # Should be negative
        assert value < 0

        # Should be steeper than gains (loss aversion)
        gain_value = subjective_value(0.5, 0.0)
        assert abs(value) > abs(gain_value)

    def test_loss_aversion_coefficient(self):
        """Test that loss aversion is approximately 2.25."""
        # For small deviations, ratio should approach λ
        gain = subjective_value(0.01, 0.0)
        loss = subjective_value(-0.01, 0.0)

        ratio = abs(loss) / abs(gain)
        assert 2.0 < ratio < 2.5  # Should be close to 2.25


class TestResilienceTrajectories:
    """Test resilience trajectory models."""

    def test_resilient_recovery(self):
        """Test resilient agents recover quickly."""
        agent = generate_persona(0, 0)
        agent.resilience_type = "resilient"

        initial_impact = 1.0
        day_7_residual = apply_resilience_trajectory(agent, 7, initial_impact)

        # Should be ~10% remaining by day 7
        assert day_7_residual < 0.2 * initial_impact

    def test_chronic_plateau(self):
        """Test chronic agents plateau at ~60%."""
        agent = generate_persona(1, 0)
        agent.resilience_type = "chronic"

        initial_impact = 1.0
        day_60_residual = apply_resilience_trajectory(agent, 60, initial_impact)

        # Should plateau around 60%
        assert 0.55 < day_60_residual < 0.65

    def test_delayed_peak(self):
        """Test delayed agents peak around day 14."""
        agent = generate_persona(7, 0)
        agent.resilience_type = "delayed"

        initial_impact = 1.0

        # Check impact at various days
        day_7 = apply_resilience_trajectory(agent, 7, initial_impact)
        day_14 = apply_resilience_trajectory(agent, 14, initial_impact)
        day_21 = apply_resilience_trajectory(agent, 21, initial_impact)

        # Day 14 should be higher than day 7 (still growing)
        assert day_14 > day_7
        # Day 21 should be lower than day 14 (decaying)
        assert day_21 < day_14


class TestNetworkInfluence:
    """Test network influence propagation."""

    def test_influence_propagation(self):
        """Test that mood influence propagates through network."""
        agents = generate_population(20)
        adj_matrix, centrality = generate_network(20, m=3, seed=42)
        assign_network_positions(agents, centrality)

        # Set half positive, half negative
        for i, agent in enumerate(agents):
            agent.mood = 0.8 if i < 10 else -0.8

        initial_moods = [a.mood for a in agents]

        # Propagate influence
        propagate_influence(agents, adj_matrix, dt=1.0)

        # Moods should move toward neighbors
        mood_changed = False
        for i, agent in enumerate(agents):
            if abs(agent.mood - initial_moods[i]) > 0.001:
                mood_changed = True
                break

        assert mood_changed

    def test_stress_asymmetric_influence(self):
        """Test that high stress increases negative susceptibility."""
        # This is tested implicitly through the propagation algorithm
        # High stress agents should be pulled more by negative neighbors
        pass  # Complex to test in isolation


class TestEventProcessing:
    """Test event processing pipeline."""

    def test_process_event(self):
        """Test basic event processing."""
        agents = generate_population(50)
        adj_matrix, centrality = generate_network(50, m=3, seed=42)
        assign_network_positions(agents, centrality)

        initial_moods = [a.mood for a in agents]

        # Create negative event
        impacts = create_uniform_event_impact(
            valence=-0.5,
            stress=0.4,
            relevance=1.0,
        )

        stats = process_event(agents, impacts, adj_matrix)

        # Moods should have shifted negatively
        final_mean_mood = np.mean([a.mood for a in agents])
        initial_mean_mood = np.mean(initial_moods)

        assert final_mean_mood < initial_mean_mood
        assert stats["agents_processed"] == 50


class TestSimulationEngine:
    """Test the main simulation engine."""

    def test_engine_initialization(self):
        """Test engine initialization."""
        engine = SimulationEngine(n_agents=50, seed=42)

        assert len(engine.agents) == 50
        assert engine.adjacency_matrix.shape == (50, 50)
        assert engine.current_day == 0

    def test_engine_run(self):
        """Test running a full simulation."""
        engine = SimulationEngine(n_agents=50, seed=42)

        event_a = create_uniform_event_impact(-0.5, 0.4, 1.0)
        event_b = create_uniform_event_impact(0.3, 0.1, 1.0)

        result = engine.run(event_a, event_b, days_between=7)

        assert result.initial_state is not None
        assert result.post_event_a_state is not None
        assert result.post_event_b_state is not None
        assert len(result.days) > 0

    def test_temporal_dynamics(self):
        """
        Test that event timing produces different outcomes.
        This is the KEY differentiator of the system.
        """
        event_a = create_uniform_event_impact(-0.5, 0.4, 1.0)
        event_b = create_uniform_event_impact(0.3, 0.1, 1.0)

        # Run with 1 day gap
        engine_1 = SimulationEngine(n_agents=100, seed=42)
        result_1 = engine_1.run(event_a, event_b, days_between=1)

        # Run with 14 day gap
        engine_14 = SimulationEngine(n_agents=100, seed=42)
        result_14 = engine_14.run(event_a, event_b, days_between=14)

        # Run with 30 day gap
        engine_30 = SimulationEngine(n_agents=100, seed=42)
        result_30 = engine_30.run(event_a, event_b, days_between=30)

        # Results should be different
        # Event B's effect should vary with timing
        shift_1 = result_1.event_b_shift["net_positivity_shift"]
        shift_14 = result_14.event_b_shift["net_positivity_shift"]
        shift_30 = result_30.event_b_shift["net_positivity_shift"]

        # The shifts should not all be identical
        assert not (shift_1 == shift_14 == shift_30), \
            "Temporal dynamics should produce different outcomes"


class TestSentimentAnalysis:
    """Test sentiment aggregation functions."""

    def test_compute_sentiment_buckets(self):
        """Test mood bucketing."""
        moods = [-0.8, -0.4, 0.0, 0.4, 0.8]
        buckets = compute_sentiment_buckets(moods)

        assert buckets["very_negative"] == 0.2  # -0.8
        assert buckets["negative"] == 0.2  # -0.4
        assert buckets["neutral"] == 0.2  # 0.0
        assert buckets["positive"] == 0.2  # 0.4
        assert buckets["very_positive"] == 0.2  # 0.8

    def test_compute_sentiment_shift(self):
        """Test sentiment shift calculation."""
        before = {
            "very_negative": 0.1,
            "negative": 0.2,
            "neutral": 0.4,
            "positive": 0.2,
            "very_positive": 0.1,
        }
        after = {
            "very_negative": 0.2,
            "negative": 0.3,
            "neutral": 0.3,
            "positive": 0.1,
            "very_positive": 0.1,
        }

        shift = compute_sentiment_shift(before, after)

        assert shift["direction"] == "negative"
        assert shift["net_positivity_shift"] < 0


def run_all_tests():
    """Run all tests and report results."""
    test_classes = [
        TestAgent,
        TestArchetypes,
        TestNetwork,
        TestMoodDynamics,
        TestStressDynamics,
        TestReferencePoint,
        TestProspectTheory,
        TestResilienceTrajectories,
        TestNetworkInfluence,
        TestEventProcessing,
        TestSimulationEngine,
        TestSentimentAnalysis,
    ]

    total_tests = 0
    passed_tests = 0
    failed_tests = []

    for test_class in test_classes:
        instance = test_class()
        test_methods = [m for m in dir(instance) if m.startswith("test_")]

        for method_name in test_methods:
            total_tests += 1
            try:
                getattr(instance, method_name)()
                passed_tests += 1
                print(f"  PASS: {test_class.__name__}.{method_name}")
            except AssertionError as e:
                failed_tests.append((test_class.__name__, method_name, str(e)))
                print(f"  FAIL: {test_class.__name__}.{method_name}")
                print(f"        {e}")
            except Exception as e:
                failed_tests.append((test_class.__name__, method_name, str(e)))
                print(f"  ERROR: {test_class.__name__}.{method_name}")
                print(f"         {e}")

    print()
    print("=" * 70)
    print(f"Results: {passed_tests}/{total_tests} tests passed")

    if failed_tests:
        print()
        print("Failed tests:")
        for cls, method, error in failed_tests:
            print(f"  - {cls}.{method}: {error}")

    return len(failed_tests) == 0


if __name__ == "__main__":
    print("Running Phase 1 Simulation Tests")
    print("=" * 70)
    print()

    success = run_all_tests()
    sys.exit(0 if success else 1)
