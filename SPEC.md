# Temporal Society Simulator: MVP Specification

## Executive Summary

This MVP demonstrates a **continuous dynamical social simulation** that models how a population's sentiment evolves through time and across sequential events. Unlike point-in-time simulators (e.g., Societies.io's current architecture), this system maintains **persistent agent state** that evolves between events according to behavioral economics principles.

The key architectural innovation: **mathematical state evolution replaces LLM inference for 95%+ of computation**, with LLMs used only for natural language generation at input/output boundaries.

---

## System Overview

### What This Demonstrates

1. **Temporal Dynamics**: Sentiment after Event B depends on when it occurs relative to Event A
2. **State Persistence**: Agents "remember" Event A when processing Event B through their evolved state
3. **Network Effects**: Influence propagates through a scale-free social network
4. **Mood Mean-Reversion**: Emotional states decay toward baseline between events
5. **Reference Point Adaptation**: What feels "normal" shifts based on recent experiences
6. **Stress Accumulation**: Repeated negative events compound; recovery takes time

### Cost Budget Analysis

**Target: <$3 per simulation run**

DeepSeek v3 pricing via OpenRouter:
- Input: $0.20 per million tokens
- Output: $0.88 per million tokens

**Token allocation strategy:**

| Component | Input Tokens | Output Tokens | Cost |
|-----------|--------------|---------------|------|
| Archetype event interpretation (2 events × 8 archetypes) | 16 × 800 = 12,800 | 16 × 150 = 2,400 | $0.005 |
| Interview response generation (10 responses) | 10 × 1,200 = 12,000 | 10 × 300 = 3,000 | $0.005 |
| Sentiment summary generation (2 summaries) | 2 × 2,000 = 4,000 | 2 × 400 = 800 | $0.002 |
| **Total** | **28,800** | **6,200** | **~$0.012** |

This leaves enormous headroom. We could scale to 500 personas with richer prompts and still stay under $0.50.

---

## Mathematical Models (The Core Innovation)

All state evolution happens through deterministic + stochastic differential equations. No LLM calls during simulation steps.

### 1. Agent State Vector

Each agent `i` maintains a continuous state vector updated at each timestep:

```
S_i(t) = {
    mood: float [-1, 1],              # Current emotional valence
    mood_baseline: float [-1, 1],     # Individual set point (static)
    mood_volatility: float [0, 1],    # How much mood swings (static)
    mood_inertia: float [0, 1],       # Resistance to mood change (static)
    
    reference_point: float [-1, 1],   # Current expectation anchor
    ref_adapt_rate_gain: float,       # How fast ref point rises after good events
    ref_adapt_rate_loss: float,       # How fast ref point falls after bad events
    
    stress: float [0, 1],             # Accumulated allostatic load
    stress_sensitivity: float,        # Individual stress reactivity
    stress_recovery: float,           # Daily stress decay rate
    
    resilience_type: enum,            # {resilient, recovery, chronic, delayed}
    days_since_major_event: int,      # For trajectory modeling
    
    archetype: int [0-7],             # Which behavioral cluster
    network_position: float,          # Centrality score (static)
    susceptibility: float,            # How much influenced by neighbors
    influence: float                  # How much influences neighbors
}
```

### 2. Mood Dynamics (Ornstein-Uhlenbeck Process)

Mood evolves via mean-reverting stochastic process:

```
d(mood_i) = θ_i × (baseline_i - mood_i) × dt + σ_i × dW_t + shock_i(t)
```

Where:
- `θ_i = 1 / (30 × mood_inertia_i)` — mean reversion speed (higher inertia = slower return)
- `σ_i = 0.02 × mood_volatility_i` — random daily fluctuation
- `dW_t` — Wiener process increment (Gaussian noise)
- `shock_i(t)` — event-induced mood change (described below)

**Discrete implementation (daily steps):**

```python
def update_mood(agent, dt=1.0):
    theta = 1.0 / (30.0 * agent.mood_inertia)
    sigma = 0.02 * agent.mood_volatility
    
    # Mean reversion component
    reversion = theta * (agent.mood_baseline - agent.mood) * dt
    
    # Stochastic component
    noise = sigma * np.random.normal(0, np.sqrt(dt))
    
    # Update
    agent.mood = np.clip(agent.mood + reversion + noise, -1, 1)
```

### 3. Reference Point Adaptation (Kőszegi-Rabin)

Reference points shift asymmetrically—faster after gains, slower after losses:

```
If event_valence > reference_point:
    # Gain domain - adapt upward relatively quickly
    Δref = ref_adapt_rate_gain × (event_valence - reference_point)
Else:
    # Loss domain - adapt downward slowly
    Δref = ref_adapt_rate_loss × (event_valence - reference_point)

reference_point += Δref
```

**Empirically-grounded defaults:**
- `ref_adapt_rate_gain = 0.30` (30% adaptation per event in gain domain)
- `ref_adapt_rate_loss = 0.15` (15% adaptation per event in loss domain)

### 4. Prospect-Theoretic Event Valuation

How an agent subjectively experiences an event depends on their reference point:

```python
def subjective_value(objective_value, reference_point):
    """
    Prospect theory value function with:
    - α = 0.88 (diminishing sensitivity)
    - λ = 2.25 (loss aversion)
    """
    x = objective_value - reference_point  # Deviation from reference
    
    if x >= 0:
        # Gain domain
        return x ** 0.88
    else:
        # Loss domain - losses hurt 2.25x more
        return -2.25 * (abs(x) ** 0.88)
```

### 5. Stress Accumulation (Allostatic Load)

Stress accumulates from negative events and decays during recovery:

```python
def update_stress(agent, event_stress_impact, dt=1.0):
    # Accumulation from event (only negative events add stress)
    if event_stress_impact > 0:
        accumulation = event_stress_impact * agent.stress_sensitivity
    else:
        accumulation = 0
    
    # Daily recovery (exponential decay toward zero)
    recovery = agent.stress * agent.stress_recovery * dt
    
    # Stress affects mood baseline temporarily
    stress_mood_penalty = -0.1 * agent.stress  # High stress depresses mood
    
    agent.stress = np.clip(agent.stress + accumulation - recovery, 0, 1)
    
    # Return mood modifier for integration with mood dynamics
    return stress_mood_penalty
```

**Cognitive impairment threshold**: When `stress > 0.7`, agent shows:
- Reduced `susceptibility` to positive influence (can't absorb good news)
- Increased `susceptibility` to negative influence (spirals more easily)
- Higher noise in decision-making

### 6. Resilience Trajectories

Different agents follow different recovery patterns after major events:

```python
def apply_resilience_trajectory(agent, days_elapsed, initial_impact):
    """
    Models how the event's effect persists over time based on resilience type.
    Returns the current residual impact as a multiplier [0, 1].
    """
    t = days_elapsed
    
    if agent.resilience_type == 'resilient':
        # Quick return to baseline - 90% recovered by day 7
        return initial_impact * np.exp(-t / 3.0)
    
    elif agent.resilience_type == 'recovery':
        # Slower recovery - 90% by day 60
        return initial_impact * np.exp(-t / 25.0)
    
    elif agent.resilience_type == 'chronic':
        # Minimal recovery - plateaus at 60% of initial impact
        return initial_impact * (0.6 + 0.4 * np.exp(-t / 10.0))
    
    elif agent.resilience_type == 'delayed':
        # Impact grows initially, then slowly fades
        peak_day = 14
        if t < peak_day:
            return initial_impact * (1 + 0.5 * (t / peak_day))
        else:
            return initial_impact * 1.5 * np.exp(-(t - peak_day) / 30.0)
```

**Population distribution (based on Bonanno's research):**
- Resilient: 50% of population
- Recovery: 25%
- Chronic: 15%
- Delayed: 10%

### 7. Network Influence Propagation

Agents influence each other's mood through network connections.

**Network Generation (Barabási-Albert scale-free):**

```python
def generate_network(n_agents, m=3):
    """
    Generate scale-free network where:
    - n_agents: total population
    - m: edges per new node (controls density)
    
    Returns adjacency matrix and centrality scores.
    """
    G = nx.barabasi_albert_graph(n_agents, m)
    
    # Compute influence metrics
    centrality = nx.eigenvector_centrality(G, max_iter=1000)
    
    # Normalize to [0, 1]
    max_cent = max(centrality.values())
    centrality = {k: v/max_cent for k, v in centrality.items()}
    
    return nx.to_numpy_array(G), centrality
```

**Influence Propagation (one timestep):**

```python
def propagate_influence(agents, adjacency_matrix, dt=1.0):
    """
    Each agent's mood is pulled toward the weighted average of neighbors.
    Influence strength depends on:
    - Edge weight (connection strength)
    - Neighbor's influence score
    - Agent's susceptibility score
    - Current stress level (high stress = more susceptible to negative)
    """
    n = len(agents)
    mood_vector = np.array([a.mood for a in agents])
    susceptibility = np.array([a.susceptibility for a in agents])
    influence = np.array([a.influence for a in agents])
    stress = np.array([a.stress for a in agents])
    
    # Weight matrix: how much agent j influences agent i
    # W_ij = A_ij × influence_j × susceptibility_i
    W = adjacency_matrix * influence.reshape(1, -1) * susceptibility.reshape(-1, 1)
    
    # Normalize rows (each agent's total incoming influence)
    row_sums = W.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1  # Avoid division by zero
    W_norm = W / row_sums
    
    # Neighbor average mood
    neighbor_mood = W_norm @ mood_vector
    
    # Influence rate (how fast mood moves toward neighbors)
    influence_rate = 0.05 * dt
    
    # Stress modulates influence asymmetrically
    # High stress: more influenced by negative neighbors, less by positive
    stress_asymmetry = np.where(
        neighbor_mood < mood_vector,
        1 + stress,      # More susceptible to negative
        1 - 0.5 * stress # Less susceptible to positive
    )
    
    # Apply influence
    mood_delta = influence_rate * stress_asymmetry * (neighbor_mood - mood_vector)
    
    for i, agent in enumerate(agents):
        agent.mood = np.clip(agent.mood + mood_delta[i], -1, 1)
```

### 8. Event Processing Pipeline

When an event occurs, we compute its impact on each agent:

```python
def process_event(agents, event_archetype_impacts, adjacency_matrix):
    """
    event_archetype_impacts: dict mapping archetype_id -> {valence, stress, relevance}
    These come from a single LLM call that interprets the event for each archetype.
    """
    for agent in agents:
        # Get archetype-level interpretation
        arch_impact = event_archetype_impacts[agent.archetype]
        
        # Add individual variation (±20%)
        individual_valence = arch_impact['valence'] * np.random.uniform(0.8, 1.2)
        individual_stress = arch_impact['stress'] * np.random.uniform(0.8, 1.2)
        relevance = arch_impact['relevance']
        
        # Compute subjective value relative to reference point
        subjective = subjective_value(individual_valence, agent.reference_point)
        
        # Scale by relevance (irrelevant events have muted impact)
        effective_impact = subjective * relevance
        
        # Apply mood shock
        mood_shock = 0.3 * effective_impact  # Scale factor
        agent.mood = np.clip(agent.mood + mood_shock, -1, 1)
        
        # Update reference point
        if individual_valence > agent.reference_point:
            agent.reference_point += agent.ref_adapt_rate_gain * (individual_valence - agent.reference_point)
        else:
            agent.reference_point += agent.ref_adapt_rate_loss * (individual_valence - agent.reference_point)
        
        # Accumulate stress (only from negative events)
        if individual_valence < 0:
            agent.stress = np.clip(
                agent.stress + individual_stress * agent.stress_sensitivity,
                0, 1
            )
        
        # Mark for resilience trajectory tracking
        if abs(effective_impact) > 0.3:  # Major event threshold
            agent.days_since_major_event = 0
            agent.last_major_impact = effective_impact
    
    # Run network influence propagation (3 rounds to simulate rapid spread)
    for _ in range(3):
        propagate_influence(agents, adjacency_matrix, dt=0.2)
```

### 9. Inter-Event Time Evolution

Between Event A and Event B, we simulate daily timesteps:

```python
def simulate_days(agents, adjacency_matrix, n_days):
    """
    Evolve agent states for n_days with no new events.
    """
    history = {
        'days': [],
        'mean_mood': [],
        'mood_std': [],
        'mean_stress': [],
        'sentiment_distribution': []
    }
    
    for day in range(n_days):
        for agent in agents:
            # 1. Mood mean-reversion
            update_mood(agent, dt=1.0)
            
            # 2. Stress recovery
            stress_penalty = update_stress(agent, event_stress_impact=0, dt=1.0)
            agent.mood = np.clip(agent.mood + stress_penalty * 0.1, -1, 1)
            
            # 3. Resilience trajectory (if recovering from major event)
            if hasattr(agent, 'last_major_impact') and agent.days_since_major_event is not None:
                agent.days_since_major_event += 1
                residual = apply_resilience_trajectory(
                    agent, 
                    agent.days_since_major_event, 
                    agent.last_major_impact
                )
                # Residual impact continues to affect mood baseline temporarily
                agent.mood = np.clip(agent.mood + 0.02 * residual, -1, 1)
        
        # 4. Daily network influence
        propagate_influence(agents, adjacency_matrix, dt=1.0)
        
        # 5. Random life events (small perturbations)
        apply_random_daily_events(agents)
        
        # Record history
        moods = [a.mood for a in agents]
        history['days'].append(day)
        history['mean_mood'].append(np.mean(moods))
        history['mood_std'].append(np.std(moods))
        history['mean_stress'].append(np.mean([a.stress for a in agents]))
        history['sentiment_distribution'].append(compute_sentiment_buckets(moods))
    
    return history

def apply_random_daily_events(agents):
    """
    Small random life events that add noise and realism.
    ~10% of agents experience a minor event each day.
    """
    for agent in agents:
        if np.random.random() < 0.10:
            # Minor event: small mood perturbation
            event_valence = np.random.choice([-0.1, -0.05, 0.05, 0.1], p=[0.2, 0.3, 0.3, 0.2])
            agent.mood = np.clip(agent.mood + event_valence, -1, 1)
            
            if event_valence < 0:
                agent.stress = np.clip(agent.stress + 0.05, 0, 1)
```

### 10. Sentiment Aggregation

Convert continuous mood values to discrete sentiment categories:

```python
def compute_sentiment_buckets(moods):
    """
    Bucket moods into sentiment categories for reporting.
    """
    moods = np.array(moods)
    return {
        'very_negative': np.sum(moods < -0.6) / len(moods),
        'negative': np.sum((moods >= -0.6) & (moods < -0.2)) / len(moods),
        'neutral': np.sum((moods >= -0.2) & (moods < 0.2)) / len(moods),
        'positive': np.sum((moods >= 0.2) & (moods < 0.6)) / len(moods),
        'very_positive': np.sum(moods >= 0.6) / len(moods)
    }

def compute_sentiment_shift(before_distribution, after_distribution):
    """
    Compute how sentiment changed between two time points.
    Returns shift metrics and natural language summary data.
    """
    # Net positivity shift
    before_net = (before_distribution['positive'] + before_distribution['very_positive']) - \
                 (before_distribution['negative'] + before_distribution['very_negative'])
    after_net = (after_distribution['positive'] + after_distribution['very_positive']) - \
                (after_distribution['negative'] + after_distribution['very_negative'])
    
    net_shift = after_net - before_net
    
    # Polarization (increase in extremes)
    before_extreme = before_distribution['very_positive'] + before_distribution['very_negative']
    after_extreme = after_distribution['very_positive'] + after_distribution['very_negative']
    polarization_shift = after_extreme - before_extreme
    
    return {
        'net_positivity_shift': net_shift,
        'polarization_shift': polarization_shift,
        'direction': 'positive' if net_shift > 0.05 else 'negative' if net_shift < -0.05 else 'neutral'
    }
```

---

## Archetype System

Instead of generating 100+ unique personas via LLM (expensive), we define 8 behavioral archetypes and sample personas from them.

### The Eight Archetypes

| ID | Name | Description | Mood Baseline | Volatility | Inertia | Stress Sensitivity | Resilience |
|----|------|-------------|---------------|------------|---------|-------------------|------------|
| 0 | Optimistic Engager | Positive, active, quick to share good news | 0.4 | 0.3 | 0.4 | 0.3 | resilient |
| 1 | Anxious Observer | Worried, attentive to threats, slow to recover | -0.1 | 0.5 | 0.6 | 0.8 | chronic |
| 2 | Steady Professional | Measured, low volatility, reference-dependent | 0.1 | 0.2 | 0.7 | 0.4 | resilient |
| 3 | Reactive Amplifier | High influence, high volatility, spreads sentiment | 0.0 | 0.7 | 0.3 | 0.5 | recovery |
| 4 | Skeptical Analyst | Questions everything, slow to shift, low susceptibility | 0.0 | 0.2 | 0.8 | 0.3 | resilient |
| 5 | Empathetic Connector | High susceptibility, absorbs network mood | 0.2 | 0.4 | 0.5 | 0.6 | recovery |
| 6 | Disengaged Lurker | Low influence, low susceptibility, minimal reaction | 0.0 | 0.1 | 0.9 | 0.2 | resilient |
| 7 | Passionate Advocate | Strong opinions, high influence, polarizing | 0.0 | 0.6 | 0.4 | 0.5 | delayed |

### Persona Generation from Archetypes

```python
def generate_persona(archetype_id, persona_id):
    """
    Generate individual persona by sampling from archetype with noise.
    """
    arch = ARCHETYPES[archetype_id]
    
    # Add ±15% individual variation to each parameter
    def vary(base, spread=0.15):
        return np.clip(base * np.random.uniform(1-spread, 1+spread), -1, 1)
    
    return {
        'id': persona_id,
        'archetype': archetype_id,
        'archetype_name': arch['name'],
        
        # Mood parameters
        'mood': vary(arch['mood_baseline']),  # Initialize at baseline
        'mood_baseline': vary(arch['mood_baseline']),
        'mood_volatility': vary(arch['volatility']),
        'mood_inertia': vary(arch['inertia']),
        
        # Reference point parameters
        'reference_point': 0.0,  # Start neutral
        'ref_adapt_rate_gain': vary(0.30),
        'ref_adapt_rate_loss': vary(0.15),
        
        # Stress parameters
        'stress': np.random.uniform(0.1, 0.3),  # Start with some baseline stress
        'stress_sensitivity': vary(arch['stress_sensitivity']),
        'stress_recovery': vary(0.1),  # ~10% daily recovery
        
        # Resilience
        'resilience_type': sample_resilience(arch['primary_resilience']),
        'days_since_major_event': None,
        'last_major_impact': None,
        
        # Network (assigned later based on archetype tendencies)
        'susceptibility': vary(arch.get('susceptibility', 0.5)),
        'influence': vary(arch.get('influence', 0.5)),
        'network_position': None  # Set after network generation
    }

def sample_resilience(primary):
    """
    Sample resilience type with primary type weighted.
    """
    weights = {'resilient': 0.1, 'recovery': 0.1, 'chronic': 0.1, 'delayed': 0.1}
    weights[primary] = 0.7  # 70% chance of primary type
    types = list(weights.keys())
    probs = [weights[t] for t in types]
    return np.random.choice(types, p=probs)
```

---

## LLM Integration Points

We use LLM calls at exactly three points:

### 1. Event Interpretation (Per Archetype)

**When**: Once per event, for each of 8 archetypes = 16 total calls for two events

**Purpose**: Translate natural language event description into numerical impact parameters

**Prompt Template**:

```
You are simulating how a specific type of person would react to a news event.

ARCHETYPE: {archetype_name}
DESCRIPTION: {archetype_description}
TYPICAL BEHAVIOR: {archetype_behavior}

EVENT: {event_description}

Rate this archetype's likely reaction on three dimensions:

1. VALENCE: How positive/negative does this event feel to them?
   Scale: -1.0 (extremely negative) to +1.0 (extremely positive)
   
2. STRESS: How much stress/anxiety does this event cause?
   Scale: 0.0 (none) to 1.0 (extreme)
   
3. RELEVANCE: How much does this event matter to their daily life?
   Scale: 0.0 (irrelevant) to 1.0 (highly relevant)

Respond in JSON format:
{"valence": X.XX, "stress": X.XX, "relevance": X.XX, "reasoning": "one sentence"}
```

**Token estimate**: ~400 input, ~80 output per call

### 2. Interview Response Generation

**When**: After simulation completes, for 5 selected personas post-Event-A and 5 post-Event-B = 10 calls

**Purpose**: Generate naturalistic responses that reflect each persona's current psychological state

**Persona Selection Strategy**:
- 1 from most positive mood quintile
- 1 from most negative mood quintile
- 1 from highest stress
- 1 hub (high centrality)
- 1 random from middle quintiles

**Prompt Template**:

```
You are roleplaying as a specific person responding to an interview question.

PERSONA PROFILE:
- Type: {archetype_name}
- Current Mood: {mood_description} (internally: {mood_value})
- Recent Experience: {recent_events_summary}
- Stress Level: {stress_description}
- Social Position: {network_description}

CONTEXT:
They recently experienced: {event_a_description}
{if_event_b: "And then, {days_between} days later: {event_b_description}"}

Their emotional journey:
- After first event: {mood_after_a}
- Current state: {current_mood}

INTERVIEW QUESTION:
"{interview_question}"

Respond AS this person would, in 2-4 sentences. Reflect their current emotional state, their personality type, and how recent events have shaped their perspective. Be authentic to their archetype - don't be artificially balanced.

RESPONSE:
```

**Token estimate**: ~600 input, ~150 output per call

### 3. Sentiment Summary Generation

**When**: Once after Event A, once after Event B = 2 calls

**Purpose**: Generate human-readable summary of population sentiment shift

**Prompt Template**:

```
You are summarizing how a simulated population's sentiment changed after an event.

EVENT: {event_description}

BEFORE EVENT:
- Very Negative: {before.very_negative}%
- Negative: {before.negative}%
- Neutral: {before.neutral}%
- Positive: {before.positive}%
- Very Positive: {before.very_positive}%
- Average Mood: {before.mean_mood}
- Average Stress: {before.mean_stress}

AFTER EVENT:
- Very Negative: {after.very_negative}%
- Negative: {after.negative}%
- Neutral: {after.neutral}%
- Positive: {after.positive}%
- Very Positive: {after.very_positive}%
- Average Mood: {after.mean_mood}
- Average Stress: {after.mean_stress}

KEY SHIFTS:
- Net Positivity Change: {net_shift}
- Polarization Change: {polarization_shift}
- Stress Change: {stress_shift}

Write a 2-3 sentence summary describing how the population's sentiment shifted. Note any interesting patterns like polarization, stress accumulation, or asymmetric effects. Be specific with numbers where meaningful.

SUMMARY:
```

**Token estimate**: ~500 input, ~120 output per call

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React/Tailwind)                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │ Event Input │  │ Time Config │  │ Question    │  │ Results     │ │
│  │ (A and B)   │  │ (days gap)  │  │ Input       │  │ Dashboard   │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         API LAYER (FastAPI)                          │
│  POST /simulate                                                      │
│  - Receives: event_a, event_b, days_between, interview_question     │
│  - Returns: sentiment_shifts, interview_responses, timeline_data    │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
│   SIMULATION ENGINE │ │   LLM SERVICE       │ │   STATE STORE       │
│   (Pure Python/     │ │   (OpenRouter API)  │ │   (In-Memory)       │
│    NumPy)           │ │                     │ │                     │
│                     │ │ - Event interpret   │ │ - Agent states      │
│ - State evolution   │ │ - Response gen      │ │ - Network matrix    │
│ - Network dynamics  │ │ - Summary gen       │ │ - History timeline  │
│ - Sentiment calc    │ │                     │ │                     │
└─────────────────────┘ └─────────────────────┘ └─────────────────────┘
```

### Simulation Flow

```
1. INITIALIZATION (0 LLM calls)
   ├── Generate 100 personas from 8 archetypes
   ├── Generate Barabási-Albert network (m=3)
   ├── Assign network positions and influence scores
   └── Initialize all state vectors

2. EVENT A PROCESSING (8 LLM calls)
   ├── LLM interprets Event A for each archetype
   ├── Mathematical: Apply event impact to all personas
   ├── Mathematical: Run 3 rounds of network influence
   ├── Record post-Event-A state snapshot
   └── LLM generates sentiment summary

3. INTER-EVENT SIMULATION (0 LLM calls)
   ├── For each day in days_between:
   │   ├── Mood mean-reversion
   │   ├── Stress decay
   │   ├── Resilience trajectory effects
   │   ├── Network influence propagation
   │   ├── Random daily events
   │   └── Record daily state
   └── Record pre-Event-B state snapshot

4. EVENT B PROCESSING (8 LLM calls)
   ├── LLM interprets Event B for each archetype
   ├── Mathematical: Apply event impact (relative to evolved reference points!)
   ├── Mathematical: Run 3 rounds of network influence
   ├── Record post-Event-B state snapshot
   └── LLM generates sentiment summary

5. INTERVIEW GENERATION (10 LLM calls)
   ├── Select 5 representative personas from post-A state
   ├── LLM generates responses for each
   ├── Select 5 representative personas from post-B state
   └── LLM generates responses for each

6. RESULTS COMPILATION (0 LLM calls)
   ├── Compile sentiment shift analysis
   ├── Compile timeline visualization data
   ├── Compile interview responses
   └── Return complete results
```

---

## Frontend Specification

### Technology Stack
- React 18+ with hooks
- Tailwind CSS for styling
- Recharts for data visualization
- React Query for API state management

### Page Layout

```
┌────────────────────────────────────────────────────────────────────────┐
│  TEMPORAL SOCIETY SIMULATOR                              [Run Simulation]│
├────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ EVENT A                                                          │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Describe the first event...                                  │ │   │
│  │ │                                                              │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ TIME BETWEEN EVENTS                                             │   │
│  │ ────────────●───────────────────────────────────── 14 days      │   │
│  │ 1 day                                              30 days      │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ EVENT B                                                          │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Describe the second event...                                 │ │   │
│  │ │                                                              │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ INTERVIEW QUESTION                                               │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ What do you think about...                                   │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
└────────────────────────────────────────────────────────────────────────┘
```

### Results Dashboard

```
┌────────────────────────────────────────────────────────────────────────┐
│  SIMULATION RESULTS                                                     │
├────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ SENTIMENT TIMELINE                                               │   │
│  │                                                                  │   │
│  │     ▲                          Event A        Event B            │   │
│  │  1.0│                             │              │               │   │
│  │     │                             ▼              ▼               │   │
│  │  0.5│──────────────────────╲─────────────────────╱───            │   │
│  │     │                       ╲                   ╱                │   │
│  │  0.0│────────────────────────╲─────────────────╱─────            │   │
│  │     │                         ╲               ╱                  │   │
│  │ -0.5│──────────────────────────╲─────────────╱───────            │   │
│  │     │                           ╲___________╱                    │   │
│  │ -1.0│                                                            │   │
│  │     └────────────────────────────────────────────────▶ Days      │   │
│  │                                                                  │   │
│  │  ── Mean Mood   ── Stress Level   [shaded: mood std dev]        │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌──────────────────────────┐  ┌──────────────────────────┐           │
│  │ AFTER EVENT A            │  │ AFTER EVENT B            │           │
│  ├──────────────────────────┤  ├──────────────────────────┤           │
│  │                          │  │                          │           │
│  │ Overall: Negative shift  │  │ Overall: Partial recovery│           │
│  │                          │  │                          │           │
│  │ "The population showed a │  │ "Despite initial         │           │
│  │ 23% increase in negative │  │ concerns, sentiment      │           │
│  │ sentiment, with stress   │  │ recovered to near-       │           │
│  │ levels rising sharply..."│  │ baseline levels..."      │           │
│  │                          │  │                          │           │
│  │ [Sentiment Bar Chart]    │  │ [Sentiment Bar Chart]    │           │
│  │ ████████ 45% negative    │  │ ████ 25% negative        │           │
│  │ ████ 30% neutral         │  │ ██████ 40% neutral       │           │
│  │ ██ 25% positive          │  │ ████ 35% positive        │           │
│  │                          │  │                          │           │
│  └──────────────────────────┘  └──────────────────────────┘           │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ INTERVIEW RESPONSES                                              │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ [After Event A]  [After Event B]                            │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                                  │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Anxious Observer (Mood: -0.4, Stress: High)                 │ │   │
│  │ │ "Honestly, I've been really worried since [Event A]. I      │ │   │
│  │ │ know everyone says it'll be fine, but I just can't shake    │ │   │
│  │ │ this feeling that things are going to get worse..."         │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                                  │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Optimistic Engager (Mood: 0.2, Stress: Low)                 │ │   │
│  │ │ "Look, [Event A] wasn't great, but I think we're making     │ │   │
│  │ │ too big a deal of it. People adapt. We've seen worse..."    │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                                  │   │
│  │ [... more responses ...]                                        │   │
│  │                                                                  │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
└────────────────────────────────────────────────────────────────────────┘
```

### Key UI Components

**1. EventInput Component**
- Textarea with character count
- Example prompts button that fills with sample events
- Validation: minimum 20 characters

**2. TimeSlider Component**
- Range slider for days between events (1-30)
- Snap points at 1, 3, 7, 14, 21, 30
- Display current value prominently

**3. SentimentTimeline Component**
- Recharts AreaChart showing mood evolution
- Vertical markers for Event A and Event B
- Shaded region for standard deviation
- Second line for stress level

**4. SentimentSummaryCard Component**
- LLM-generated text summary
- Horizontal bar chart of sentiment distribution
- Key metrics: net shift, polarization, stress change

**5. InterviewResponseCard Component**
- Archetype badge with icon
- Mood indicator (color gradient from red to green)
- Stress indicator (icon intensity)
- Quote-styled response text

**6. SimulationProgress Component**
- Step indicator showing current phase
- Estimated time remaining
- Cancel button

---

## Backend Implementation

### Project Structure

```
backend/
├── main.py                 # FastAPI app entry point
├── config.py               # Environment variables, constants
├── models/
│   ├── __init__.py
│   ├── agent.py            # Agent dataclass and state
│   ├── archetype.py        # Archetype definitions
│   └── network.py          # Network generation
├── simulation/
│   ├── __init__.py
│   ├── engine.py           # Main simulation loop
│   ├── dynamics.py         # Mood, stress, reference point math
│   ├── events.py           # Event processing
│   └── network_influence.py # Propagation algorithms
├── llm/
│   ├── __init__.py
│   ├── client.py           # OpenRouter API wrapper
│   ├── prompts.py          # Prompt templates
│   └── parsers.py          # Response parsing
└── api/
    ├── __init__.py
    ├── routes.py           # API endpoints
    └── schemas.py          # Pydantic models
```

### API Endpoints

**POST /api/simulate**

Request body:
```json
{
    "event_a": "string (required, 20-500 chars)",
    "event_b": "string (required, 20-500 chars)",
    "days_between": "integer (required, 1-30)",
    "interview_question": "string (required, 10-200 chars)",
    "config": {
        "n_agents": "integer (optional, default 100)",
        "network_m": "integer (optional, default 3)",
        "random_seed": "integer (optional)"
    }
}
```

Response body:
```json
{
    "simulation_id": "uuid",
    "timeline": {
        "days": [0, 1, 2, ...],
        "mean_mood": [0.1, 0.05, -0.1, ...],
        "mood_std": [0.2, 0.22, 0.25, ...],
        "mean_stress": [0.2, 0.25, 0.3, ...],
        "events": [
            {"day": 0, "type": "event_a", "label": "Event A"},
            {"day": 14, "type": "event_b", "label": "Event B"}
        ]
    },
    "sentiment_after_a": {
        "distribution": {
            "very_negative": 0.15,
            "negative": 0.30,
            "neutral": 0.25,
            "positive": 0.20,
            "very_positive": 0.10
        },
        "summary": "LLM-generated summary text...",
        "metrics": {
            "mean_mood": -0.15,
            "mean_stress": 0.45,
            "net_shift": -0.25,
            "polarization": 0.08
        }
    },
    "sentiment_after_b": {
        // Same structure as above
    },
    "interviews": {
        "after_a": [
            {
                "persona_id": 42,
                "archetype": "Anxious Observer",
                "mood": -0.4,
                "stress": 0.7,
                "response": "LLM-generated response..."
            },
            // ... 4 more
        ],
        "after_b": [
            // ... 5 responses
        ]
    },
    "meta": {
        "total_llm_calls": 28,
        "estimated_cost": 0.012,
        "simulation_time_ms": 3500
    }
}
```

### OpenRouter Integration

```python
# llm/client.py

import httpx
from typing import Optional

class OpenRouterClient:
    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.model = "deepseek/deepseek-chat-v3-0324"
        self.provider = {"order": ["DeepSeek"]}  # Use DeepSeek directly
    
    async def complete(
        self, 
        messages: list[dict],
        max_tokens: int = 200,
        temperature: float = 0.7
    ) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.BASE_URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://temporal-society-sim.demo",
                    "X-Title": "Temporal Society Simulator"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "provider": self.provider
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
```

---

## Testing the Temporal Dynamics

The key differentiator of this system is that **the same Event B produces different results depending on when it occurs**. Here's how to validate this:

### Test Case 1: Immediate vs. Delayed Event B

**Setup**:
- Event A: "A major tech company announces 10,000 layoffs"
- Event B: "The same company announces a new AI product that could create 5,000 jobs"
- Interview: "How do you feel about the tech industry's future?"

**Comparison**:
- Run 1: days_between = 1
- Run 2: days_between = 14
- Run 3: days_between = 30

**Expected behavior**:
- At day 1: Reference points haven't adapted. Event B feels like a relative gain but population is still reeling.
- At day 14: Partial mood recovery has occurred. Event B meets a population with lowered expectations (adapted reference points), so the positive news has greater subjective impact.
- At day 30: Near-complete recovery for resilient agents. Event B is evaluated against near-baseline reference points—less "relief" effect, more neutral evaluation.

### Test Case 2: Stress Accumulation

**Setup**:
- Event A: "Government announces surprise tax increase affecting middle class"
- Event B: "New study shows housing prices will continue rising"
- Interview: "What are your plans for the next year?"

**Expected behavior**:
- Both events are negative, so stress accumulates
- The compound effect should be greater than sum of parts
- Interview responses should show more anxiety, less future planning
- Chronic-resilience agents should show particularly degraded responses

### Test Case 3: Hub Influence

**Setup**:
- Event A: "Influencer with millions of followers endorses controversial position"
- Event B: "Major news outlet debunks the influencer's claims"
- Interview: "What sources do you trust for information?"

**Expected behavior**:
- Network hubs should show larger initial reaction to Event A
- Influence should cascade outward from hubs
- Event B's correction should face uphill battle against anchored opinions
- Agents far from hubs may barely register either event

---

## Deployment Considerations

### Environment Variables

```
OPENROUTER_API_KEY=your_key_here
FRONTEND_URL=http://localhost:3000
LOG_LEVEL=INFO
MAX_SIMULATION_AGENTS=200
DEFAULT_SIMULATION_AGENTS=100
```

### Performance Targets

| Metric | Target | Notes |
|--------|--------|-------|
| Simulation time (100 agents, 14 days) | < 5 seconds | Excludes LLM latency |
| LLM response time | < 3 seconds per call | DeepSeek is fast |
| Total end-to-end time | < 30 seconds | For typical simulation |
| Memory usage | < 200 MB | Agent states are lightweight |

### Cost Monitoring

Implement per-simulation cost tracking:
```python
class CostTracker:
    INPUT_COST_PER_M = 0.20
    OUTPUT_COST_PER_M = 0.88
    
    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
    
    def add(self, input_tokens: int, output_tokens: int):
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
    
    @property
    def total_cost(self) -> float:
        return (
            self.input_tokens / 1_000_000 * self.INPUT_COST_PER_M +
            self.output_tokens / 1_000_000 * self.OUTPUT_COST_PER_M
        )
```

---

## Future Extensions (Beyond MVP)

These are explicitly **out of scope** for the MVP but noted for discussion with James:

1. **Persona customization**: Upload LinkedIn data to generate realistic personas
2. **Network topology options**: Beyond scale-free (small-world, clustered, etc.)
3. **Multi-event sequences**: More than 2 events with branching paths
4. **A/B testing mode**: Compare different Event B variants
5. **Real-time collaboration**: Multiple users viewing same simulation
6. **Export to Societies.io format**: Integration pathway

---

## Appendix: Mathematical Parameter Summary

| Parameter | Symbol | Default | Range | Source |
|-----------|--------|---------|-------|--------|
| Loss aversion coefficient | λ | 2.25 | 1.5-3.0 | Kahneman & Tversky 1992 |
| Diminishing sensitivity | α | 0.88 | 0.7-1.0 | Kahneman & Tversky 1992 |
| Reference adapt rate (gain) | θ_g | 0.30 | 0.2-0.5 | Arkes et al. 2007 |
| Reference adapt rate (loss) | θ_l | 0.15 | 0.1-0.25 | Arkes et al. 2007 |
| Mood mean-reversion rate | θ_m | varies | 0.01-0.1 | DynAffect model |
| Daily stress recovery | r_s | 0.10 | 0.05-0.2 | Allostatic load literature |
| Network influence rate | β | 0.05 | 0.01-0.1 | Fowler & Christakis 2008 |
| First-degree happiness contagion | c_1 | 0.25 | 0.15-0.35 | Framingham study |
| Resilient trajectory decay | τ_r | 3.0 days | 2-5 | Bonanno 2004 |
| Recovery trajectory decay | τ_rec | 25.0 days | 15-40 | Bonanno 2004 |
| Chronic trajectory floor | f_c | 0.60 | 0.4-0.8 | Bonanno 2004 |
| Delayed trajectory peak | d_p | 14 days | 7-21 | Bonanno 2004 |

---

## Conclusion

This MVP demonstrates that **continuous dynamical social simulation is not only theoretically sound but practically implementable**. By using mathematical models for state evolution and reserving LLM calls for natural language interfaces, we achieve:

1. **Rich temporal dynamics** that point-in-time simulators cannot capture
2. **Explainable behavior** through interpretable mathematical models
3. **Cost efficiency** (<$0.05 per simulation vs. potentially $10+ for naive LLM approaches)
4. **Scientific grounding** in behavioral economics literature

The system is designed to demonstrate value to Societies.io as a natural extension of their architecture—not a replacement, but an enhancement that opens new product lines (campaign timing, crisis simulation, longitudinal tracking) that their current point-in-time approach cannot address.
