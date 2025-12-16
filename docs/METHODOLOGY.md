# Methodology

This document describes the theoretical foundation and implementation details of the Temporal Society Simulator.

## Table of Contents

1. [Theoretical Foundation](#theoretical-foundation)
2. [Agent Model](#agent-model)
3. [The 18 Archetypes](#the-18-archetypes)
4. [Network Model](#network-model)
5. [Event Processing](#event-processing)
6. [Interview Generation](#interview-generation)
7. [Limitations](#limitations)

---

## Theoretical Foundation

The simulator draws on several areas of behavioral economics and psychology:

### Hedonic Adaptation

People's emotional responses tend to return to a baseline level over time, regardless of positive or negative events. This "hedonic treadmill" means that even significant life events have diminishing effects on well-being.

**In the simulation:** Each agent has a `mood_baseline` they revert toward, with the rate determined by `mood_inertia`.

### Prospect Theory (Kahneman & Tversky)

People evaluate outcomes relative to a reference point rather than in absolute terms. Key features:

- **Reference dependence**: The same outcome can feel like a gain or loss depending on expectations
- **Loss aversion**: Losses feel roughly 2x as painful as equivalent gains feel good
- **Diminishing sensitivity**: Impact decreases as magnitude increases

**In the simulation:** Each agent maintains a `reference_point` that adapts over time. Events are evaluated as gains or losses relative to this point.

### Stress and Allostatic Load

Chronic stress accumulates and affects how people respond to new challenges. High stress increases sensitivity to negative events and impairs recovery.

**In the simulation:** Agents have a `stress` level that accumulates from negative events and decays over time. Stress sensitivity varies by archetype.

### Social Contagion

Emotions and behaviors spread through social networks. The structure of the network determines how quickly and widely sentiment propagates.

**In the simulation:** Agents are connected in a scale-free network and influence each other's moods based on their `susceptibility` and `influence` parameters.

---

## Agent Model

Each agent maintains a continuous state vector with the following components:

### Mood Parameters

| Parameter | Range | Description |
|-----------|-------|-------------|
| `mood` | [-1, 1] | Current emotional valence |
| `mood_baseline` | [-1, 1] | Set point for mean reversion |
| `mood_volatility` | [0, 1] | Amplitude of response to events |
| `mood_inertia` | [0, 1] | Resistance to mood change |

### Reference Point (Prospect Theory)

| Parameter | Range | Description |
|-----------|-------|-------------|
| `reference_point` | [-1, 1] | Current expectation anchor |
| `ref_adapt_rate_gain` | [0.1, 0.5] | Adaptation speed after gains |
| `ref_adapt_rate_loss` | [0.05, 0.3] | Adaptation speed after losses |

### Stress / Allostatic Load

| Parameter | Range | Description |
|-----------|-------|-------------|
| `stress` | [0, 1] | Accumulated stress level |
| `stress_sensitivity` | [0, 1] | Reactivity to stressful events |
| `stress_recovery` | [0.05, 0.2] | Daily stress decay rate |

### Resilience

Each agent has a resilience type that determines their recovery pattern:

- **Resilient**: Quick return to baseline with minimal long-term impact
- **Recovery**: Slower return to baseline over extended period
- **Chronic**: Incomplete recovery, baseline shifts toward stress
- **Delayed**: Initial coping followed by delayed negative response

### Network Position

| Parameter | Range | Description |
|-----------|-------|-------------|
| `susceptibility` | [0, 1] | Influence from neighbors |
| `influence` | [0, 1] | Influence on neighbors |
| `network_position` | [0, 1] | Eigenvector centrality |

---

## The 18 Archetypes

Rather than generating unique personas via LLM, we define 18 behavioral archetypes. Individual agents are sampled with ±15% variation.

### Original 8 Archetypes

1. **Optimistic Engager**: Positive baseline, moderate volatility, high influence. Quick to share good news.

2. **Anxious Observer**: Slightly negative baseline, high volatility and stress sensitivity. Attentive to threats.

3. **Steady Professional**: Low volatility, high inertia. Measured responses, reference-dependent.

4. **Reactive Amplifier**: High volatility and influence. Spreads sentiment rapidly through network.

5. **Skeptical Analyst**: Low volatility and susceptibility. Questions information, slow to shift.

6. **Empathetic Connector**: High susceptibility. Absorbs and reflects network mood.

7. **Disengaged Lurker**: Low across all dimensions. Minimal reaction to events or network.

8. **Passionate Advocate**: High volatility and influence. Strong opinions, can polarize network.

### Additional 10 Archetypes

9. **Pragmatic Realist**: Fact-focused, objective assessment of situations.

10. **Nostalgic Traditionalist**: Values stability, compares new events to past, resistant to change.

11. **Curious Explorer**: Open-minded, adaptable, seeks diverse perspectives.

12. **Protective Guardian**: Family-focused, community-minded, alert to risks.

13. **Cynical Veteran**: Low trust in institutions, expects disappointment, seen it all.

14. **Hopeful Idealist**: Believes in positive outcomes, resilient optimism.

15. **Competitive Achiever**: Views events as opportunities or threats to personal success.

16. **Quiet Contemplator**: Deep thinker, slow to react but forms lasting opinions.

17. **Social Harmonizer**: Seeks consensus, uncomfortable with conflict, peacemaker.

18. **Contrarian Challenger**: Questions mainstream, independent, can be provocative.

---

## Network Model

### Barabási-Albert Model

The social network uses preferential attachment (Barabási-Albert model):

1. Start with `m` fully connected nodes
2. Add nodes one at a time
3. Each new node connects to `m` existing nodes
4. Connection probability proportional to existing degree

This produces scale-free networks with:
- Few "hub" nodes with many connections
- Many nodes with few connections
- Realistic cascade dynamics

### Parameters

- `n_agents`: 100 (default)
- `network_m`: 3 (edges per new node)

### Influence Propagation

At each time step:

```
neighbor_influence = sum(
    edge_weight * neighbor.influence * neighbor.mood
    for neighbor in agent.neighbors
)

mood_delta = agent.susceptibility * neighbor_influence / normalization
```

Hub nodes with high influence can shift collective mood significantly.

---

## Event Processing

### 1. LLM Interpretation

For each archetype, the LLM determines:

- **Direction**: Positive (+1), negative (-1), or neutral (0)
- **Magnitude**: How significant (0.0 to 1.0)
- **Uncertainty**: How predictable the outcome (0.0 to 1.0)

### 2. Individual Impact Calculation

```python
# Base impact from LLM interpretation
base_impact = direction * magnitude

# Modify by individual volatility
personal_impact = base_impact * agent.mood_volatility

# Prospect theory adjustment
if base_impact < 0:
    personal_impact *= LOSS_AVERSION  # ~2.25

# Stress amplification for negative events
if base_impact < 0:
    personal_impact *= (1 + agent.stress * agent.stress_sensitivity)

# Reference point comparison
perceived_impact = personal_impact - agent.reference_point
```

### 3. State Updates

After impact calculation:

```python
# Update mood
agent.mood += perceived_impact
agent.clamp_mood()

# Update stress (negative events only)
if perceived_impact < 0:
    stress_delta = abs(perceived_impact) * agent.stress_sensitivity
    agent.stress += stress_delta
    agent.clamp_stress()

# Update reference point
if perceived_impact > 0:
    agent.reference_point += perceived_impact * agent.ref_adapt_rate_gain
else:
    agent.reference_point += perceived_impact * agent.ref_adapt_rate_loss
agent.clamp_reference_point()
```

### 4. Daily Updates (Between Events)

For each day between events:

```python
# Mean reversion of mood
reversion = (agent.mood_baseline - agent.mood) * MOOD_REVERSION_RATE
agent.mood += reversion * (1 - agent.mood_inertia)

# Stress recovery
agent.stress *= (1 - agent.stress_recovery)

# Network influence
apply_network_influence(agent)
```

---

## Interview Generation

### Selection Criteria

From 100 agents, we select ~5 for interviews based on:
- Representation across archetypes
- Interesting state combinations (high stress + positive mood, etc.)
- Diverse positions in the network

### Prompt Structure

The LLM receives:
1. Agent's archetype description
2. Current mood level (with verbal label)
3. Current stress level
4. The event description
5. The interview question

### Response Generation

The LLM generates a first-person response (2-3 sentences) that:
- Reflects the archetype's communication style
- Incorporates the emotional state
- Addresses the interview question
- Maintains consistency with the event context

---

## Limitations

### What the Simulation Doesn't Capture

1. **Individual Complexity**: Real people are more nuanced than 18 archetypes
2. **Information Asymmetry**: Not everyone receives information simultaneously
3. **Behavioral Responses**: People take actions that change their situations
4. **External Factors**: Economic conditions, weather, health, etc.
5. **Cultural Context**: Different communities interpret events differently
6. **Media Effects**: How information is framed matters significantly

### Model Assumptions

1. All agents receive events simultaneously
2. Network structure is static during simulation
3. Parameters are not calibrated to specific populations
4. LLM interpretations may not match real perceptions

### Appropriate Use

This tool is for **educational and exploratory purposes**. It demonstrates concepts from behavioral economics and agent-based modeling but should not be used to:

- Make predictions about real communities
- Inform policy decisions
- Claim scientific accuracy

---

## References

- Kahneman, D., & Tversky, A. (1979). Prospect Theory: An Analysis of Decision under Risk
- Barabási, A.-L., & Albert, R. (1999). Emergence of Scaling in Random Networks
- Brickman, P., & Campbell, D. T. (1971). Hedonic Relativism and Planning the Good Society
- Bonanno, G. A. (2004). Loss, Trauma, and Human Resilience
- Christakis, N. A., & Fowler, J. H. (2013). Social Contagion Theory
