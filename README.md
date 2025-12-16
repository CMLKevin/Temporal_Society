# Temporal Society Simulator

A web application that simulates how a population of diverse personalities responds to sequential events over time. Built with behavioral economics principles and agent-based modeling.

## Overview

The Temporal Society Simulator explores collective sentiment dynamics by modeling 100 virtual individuals (agents) across 18 behavioral archetypes. Each agent has unique characteristics including mood baseline, volatility, stress sensitivity, and social influence. When events occur, the simulation tracks how mood and stress propagate through the population over time.

## Features

- **18 Behavioral Archetypes**: From Optimistic Engagers to Contrarian Challengers
- **Temporal Dynamics**: The gap between events affects how people respond
- **Social Network**: Agents influence each other through a scale-free network
- **AI-Powered**: LLM interprets events and generates authentic interview responses
- **Interactive Dashboard**: Visualize sentiment timelines and explore individual responses

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenRouter API key (for LLM calls)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SocietiesX2
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt

   # Create .env file
   echo "OPENROUTER_API_KEY=your_key_here" > .env
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

4. **Run the Application**

   In one terminal (backend):
   ```bash
   cd backend
   python main.py
   ```

   In another terminal (frontend):
   ```bash
   cd frontend
   npm run dev
   ```

5. **Open** http://localhost:5173 in your browser

## Architecture

```
SocietiesX2/
├── backend/           # FastAPI backend
│   ├── api/           # REST endpoints
│   ├── models/        # Data models (Agent, Archetype)
│   ├── simulation/    # Core simulation engine
│   ├── llm/           # LLM integration via OpenRouter
│   └── tests/         # Test suite
│
├── frontend/          # React frontend
│   ├── src/
│   │   ├── api/       # API client and hooks
│   │   ├── components/# UI components
│   │   └── lib/       # Utilities and constants
│   └── ...
│
└── docs/              # Documentation
    └── METHODOLOGY.md # Detailed methodology
```

## API Reference

### POST /api/simulate

Run a simulation with two events.

**Request Body:**
```json
{
  "event_a": "Description of the first event",
  "event_b": "Description of the second event",
  "days_between": 14,
  "interview_question": "What question to ask agents?"
}
```

**Response:**
```json
{
  "simulation_id": "uuid",
  "timeline": { ... },
  "sentiment_after_a": { ... },
  "sentiment_after_b": { ... },
  "interviews": {
    "after_a": [...],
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

### Environment Variables

**Backend (.env):**
```
OPENROUTER_API_KEY=your_key_here
LLM_MODEL=anthropic/claude-3-haiku-20240307
N_AGENTS=100
NETWORK_M=3
```

**Frontend (.env):**
```
VITE_API_URL=http://localhost:8000
```

## Development

### Running Tests

```bash
# Backend tests
cd backend
python -m pytest tests/ -v

# Type checking
cd frontend
npx tsc --noEmit
```

### Building for Production

```bash
# Frontend build
cd frontend
npm run build

# The build output will be in frontend/dist/
```

## License

MIT License
