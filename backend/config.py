"""
Configuration and mathematical constants for the Temporal Society Simulator.

All parameters are empirically grounded from behavioral economics literature.
See SPEC.md Appendix for sources.
"""

# =============================================================================
# Prospect Theory Parameters (Kahneman & Tversky 1992)
# =============================================================================

# Loss aversion coefficient - losses hurt λ times more than equivalent gains
LOSS_AVERSION = 2.25  # Range: 1.5-3.0

# Diminishing sensitivity exponent - curvature of value function
DIMINISHING_SENSITIVITY = 0.88  # Range: 0.7-1.0


# =============================================================================
# Reference Point Adaptation (Arkes et al. 2007, Koszegi-Rabin model)
# =============================================================================

# How fast reference point rises after gains (30% per event)
REF_ADAPT_RATE_GAIN = 0.30  # Range: 0.2-0.5

# How fast reference point falls after losses (15% per event)
REF_ADAPT_RATE_LOSS = 0.15  # Range: 0.1-0.25


# =============================================================================
# Mood Dynamics (DynAffect model, Ornstein-Uhlenbeck process)
# =============================================================================

# Base mean-reversion timescale in days (modified by individual inertia)
MOOD_REVERSION_BASE_DAYS = 30.0

# Base noise coefficient (modified by individual volatility)
MOOD_NOISE_COEFFICIENT = 0.02


# =============================================================================
# Stress / Allostatic Load
# =============================================================================

# Default daily stress recovery rate (exponential decay)
STRESS_RECOVERY_RATE = 0.10  # Range: 0.05-0.2

# Threshold above which stress causes cognitive impairment
STRESS_IMPAIRMENT_THRESHOLD = 0.7

# Mood penalty coefficient from high stress
STRESS_MOOD_PENALTY_COEFFICIENT = 0.1


# =============================================================================
# Network Influence (Fowler & Christakis 2008, Framingham study)
# =============================================================================

# Base rate of mood influence from neighbors per day
NETWORK_INFLUENCE_RATE = 0.05  # Range: 0.01-0.1

# First-degree happiness contagion coefficient
HAPPINESS_CONTAGION_COEFFICIENT = 0.25  # Range: 0.15-0.35


# =============================================================================
# Resilience Trajectories (Bonanno 2004)
# =============================================================================

# Resilient: time constant for exponential decay (90% recovered by day 7)
RESILIENT_DECAY_TAU = 3.0  # Range: 2-5 days

# Recovery: time constant for slower recovery (90% recovered by day 60)
RECOVERY_DECAY_TAU = 25.0  # Range: 15-40 days

# Chronic: floor multiplier (plateaus at this fraction of initial impact)
CHRONIC_FLOOR = 0.60  # Range: 0.4-0.8

# Chronic: decay time constant before reaching floor
CHRONIC_DECAY_TAU = 10.0

# Delayed: day at which impact peaks
DELAYED_PEAK_DAY = 14  # Range: 7-21 days

# Delayed: peak multiplier (impact grows to this before decaying)
DELAYED_PEAK_MULTIPLIER = 1.5

# Delayed: decay time constant after peak
DELAYED_DECAY_TAU = 30.0


# =============================================================================
# Population Distribution for Resilience Types
# =============================================================================

RESILIENCE_DISTRIBUTION = {
    "resilient": 0.50,  # 50% of population
    "recovery": 0.25,   # 25%
    "chronic": 0.15,    # 15%
    "delayed": 0.10,    # 10%
}


# =============================================================================
# Event Processing
# =============================================================================

# Scale factor for converting subjective value to mood shock
EVENT_MOOD_SHOCK_SCALE = 0.3

# Threshold for marking an event as "major" (triggers resilience tracking)
MAJOR_EVENT_THRESHOLD = 0.3

# Individual variation range for event interpretation (±20%)
INDIVIDUAL_VARIATION_MIN = 0.8
INDIVIDUAL_VARIATION_MAX = 1.2

# Number of influence propagation rounds after an event
EVENT_INFLUENCE_ROUNDS = 3

# Time step for each influence round after event
EVENT_INFLUENCE_DT = 0.2


# =============================================================================
# Daily Random Events
# =============================================================================

# Probability that an agent experiences a minor event each day
DAILY_EVENT_PROBABILITY = 0.10

# Possible valence values for minor daily events
DAILY_EVENT_VALENCES = [-0.1, -0.05, 0.05, 0.1]

# Probability weights for each valence (slightly negative bias)
DAILY_EVENT_WEIGHTS = [0.2, 0.3, 0.3, 0.2]

# Stress added from negative daily events
DAILY_EVENT_STRESS = 0.05


# =============================================================================
# Simulation Defaults
# =============================================================================

DEFAULT_N_AGENTS = 100
DEFAULT_NETWORK_M = 3  # Edges per new node in Barabasi-Albert
MAX_SIMULATION_AGENTS = 200


# =============================================================================
# LLM Configuration (OpenRouter / DeepSeek)
# =============================================================================

# OpenRouter API endpoint
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

# Model selection
LLM_MODEL = "deepseek/deepseek-chat-v3-0324"
LLM_PROVIDER = {
    "order": ["Baseten"],
    "quantizations": ["fp8"],
    "allow_fallbacks": True,
}

# Token pricing (per million tokens) - DeepSeek v3 via OpenRouter
LLM_INPUT_COST_PER_M = 0.20
LLM_OUTPUT_COST_PER_M = 0.88

# Retry configuration
LLM_MAX_RETRIES = 3
LLM_RETRY_DELAY_BASE = 1.0  # seconds, exponential backoff
LLM_REQUEST_TIMEOUT = 30.0  # seconds

# Token limits for different prompt types
EVENT_INTERPRETATION_MAX_TOKENS = 200
INTERVIEW_RESPONSE_MAX_TOKENS = 300
SENTIMENT_SUMMARY_MAX_TOKENS = 200

# Default temperature for LLM calls
LLM_DEFAULT_TEMPERATURE = 0.7


# =============================================================================
# API Configuration
# =============================================================================

# CORS settings
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",  # Vite default
]

# Request validation
MIN_EVENT_LENGTH = 20
MAX_EVENT_LENGTH = 500
MIN_QUESTION_LENGTH = 10
MAX_QUESTION_LENGTH = 200
MIN_DAYS_BETWEEN = 1
MAX_DAYS_BETWEEN = 30
