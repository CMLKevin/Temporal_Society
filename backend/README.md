# Backend

FastAPI backend for the Temporal Society Simulator, implementing the agent-based simulation engine and LLM integration.

## Tech Stack

- **FastAPI** - Web framework
- **NumPy** - Numerical operations
- **NetworkX** - Graph/network modeling
- **httpx** - Async HTTP client for LLM calls
- **Pydantic** - Data validation
- **pytest** - Testing

## Project Structure

```
backend/
├── api/
│   ├── routes.py       # API endpoints
│   └── schemas.py      # Request/response schemas
│
├── models/
│   ├── agent.py        # Agent state dataclass
│   └── archetype.py    # 18 archetype definitions
│
├── simulation/
│   ├── engine.py       # Core simulation loop
│   ├── events.py       # Event impact processing
│   ├── network.py      # Social network generation
│   └── dynamics.py     # Mood/stress update logic
│
├── llm/
│   ├── __init__.py     # LLM integration
│   └── prompts.py      # Prompt templates
│
├── tests/
│   └── test_simulation.py
│
├── config.py           # Configuration constants
├── main.py             # Application entry point
└── requirements.txt    # Dependencies
```

## Running

### Setup

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file:

```
OPENROUTER_API_KEY=your_key_here
LLM_MODEL=anthropic/claude-3-haiku-20240307
```

### Run Server

```bash
python main.py
```

Server starts at http://localhost:8000

### Run Tests

```bash
python -m pytest tests/ -v
```

## API Endpoints

### POST /api/simulate

Run a full simulation with two events.

**Request:**
```json
{
  "event_a": "string (20-500 chars)",
  "event_b": "string (20-500 chars)",
  "days_between": "int (1-30)",
  "interview_question": "string (10-200 chars)",
  "config": {
    "n_agents": 100,
    "network_m": 3,
    "random_seed": null
  }
}
```

**Response:**
```json
{
  "simulation_id": "uuid",
  "timeline": {
    "days": [...],
    "mood_mean": [...],
    "mood_std": [...],
    "stress_mean": [...]
  },
  "sentiment_after_a": {
    "summary": "LLM-generated summary",
    "distribution": {...},
    "metrics": {...}
  },
  "sentiment_after_b": {...},
  "interviews": {
    "after_a": [
      {
        "persona_id": 0,
        "archetype": "Optimistic Engager",
        "mood": 0.3,
        "stress": 0.2,
        "response": "LLM-generated interview response"
      }
    ],
    "after_b": [...]
  },
  "meta": {
    "total_llm_calls": 28,
    "estimated_cost": 0.05,
    "simulation_time_ms": 45000
  }
}
```

### GET /api/health

Health check endpoint.

## Configuration

Key constants in `config.py`:

```python
# Simulation
N_AGENTS = 100
NETWORK_M = 3

# Mood dynamics
MOOD_REVERSION_RATE = 0.1
STRESS_RECOVERY_RATE = 0.1

# Prospect theory
LOSS_AVERSION = 2.25
REF_ADAPT_RATE_GAIN = 0.3
REF_ADAPT_RATE_LOSS = 0.15

# LLM
LLM_MODEL = "anthropic/claude-3-haiku-20240307"
```

## The 18 Archetypes

Each archetype defines baseline behavioral parameters:

| ID | Name | Mood Baseline | Volatility | Influence |
|----|------|---------------|------------|-----------|
| 0 | Optimistic Engager | 0.4 | 0.3 | 0.6 |
| 1 | Anxious Observer | -0.1 | 0.5 | 0.3 |
| 2 | Steady Professional | 0.1 | 0.2 | 0.5 |
| 3 | Reactive Amplifier | 0.0 | 0.7 | 0.8 |
| 4 | Skeptical Analyst | 0.0 | 0.2 | 0.4 |
| 5 | Empathetic Connector | 0.2 | 0.4 | 0.6 |
| 6 | Disengaged Lurker | 0.0 | 0.1 | 0.1 |
| 7 | Passionate Advocate | 0.0 | 0.6 | 0.9 |
| 8 | Pragmatic Realist | 0.0 | 0.25 | 0.5 |
| 9 | Nostalgic Traditionalist | -0.1 | 0.35 | 0.4 |
| 10 | Curious Explorer | 0.25 | 0.4 | 0.5 |
| 11 | Protective Guardian | 0.15 | 0.45 | 0.55 |
| 12 | Cynical Veteran | -0.2 | 0.25 | 0.35 |
| 13 | Hopeful Idealist | 0.35 | 0.35 | 0.6 |
| 14 | Competitive Achiever | 0.1 | 0.5 | 0.65 |
| 15 | Quiet Contemplator | 0.05 | 0.15 | 0.3 |
| 16 | Social Harmonizer | 0.2 | 0.3 | 0.45 |
| 17 | Contrarian Challenger | -0.05 | 0.55 | 0.7 |

## Adding New Archetypes

1. Add definition to `models/archetype.py`:
   ```python
   18: {
       "name": "New Archetype",
       "description": "Description here",
       "mood_baseline": 0.0,
       "volatility": 0.3,
       "inertia": 0.5,
       "stress_sensitivity": 0.4,
       "primary_resilience": "resilient",
       "susceptibility": 0.5,
       "influence": 0.5,
   },
   ```

2. Update `models/agent.py` validation bounds

3. Add frontend config in `frontend/src/lib/archetypes.ts`

4. Run tests to verify
