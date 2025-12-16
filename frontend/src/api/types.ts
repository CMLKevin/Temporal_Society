export interface SimulationConfig {
  n_agents?: number
  network_m?: number
  random_seed?: number
}

export interface SimulationRequest {
  event_a: string
  event_b: string
  days_between: number
  interview_question: string
  config?: SimulationConfig
}

export interface SentimentDistribution {
  very_negative: number
  negative: number
  neutral: number
  positive: number
  very_positive: number
}

export interface SentimentMetrics {
  mean_mood: number
  mean_stress: number
  net_shift?: number
  polarization?: number
}

export interface SentimentShift {
  net_positivity_shift: number
  polarization_shift: number
  direction: 'positive' | 'negative' | 'neutral'
}

export interface SentimentResult {
  distribution: SentimentDistribution
  summary: string
  metrics: SentimentMetrics
  shift?: SentimentShift
}

export interface EventMarker {
  day: number
  type: 'event_a' | 'event_b'
  label: string
}

export interface TimelineData {
  days: number[]
  mean_mood: number[]
  mood_std: number[]
  mean_stress: number[]
  events: EventMarker[]
}

export interface InterviewResponse {
  persona_id: number
  archetype: string
  mood: number
  stress: number
  response: string
}

export interface InterviewResults {
  after_a: InterviewResponse[]
  after_b: InterviewResponse[]
}

export interface SimulationMeta {
  total_llm_calls: number
  estimated_cost: number
  simulation_time_ms: number
}

export interface SimulationResponse {
  simulation_id: string
  timeline: TimelineData
  sentiment_after_a: SentimentResult
  sentiment_after_b: SentimentResult
  interviews: InterviewResults
  meta: SimulationMeta
  network?: NetworkData
}

// Network Visualization Types

export interface AgentState {
  id: number
  archetype: string
  mood: number
  stress: number
  reference_point: number
  mood_baseline: number
  mood_volatility: number
  susceptibility: number
  influence: number
  network_position: number
  resilience_type: string
}

export interface NetworkEdge {
  source: number
  target: number
}

export interface NetworkData {
  agents_after_a: AgentState[]
  agents_after_b: AgentState[]
  edges: NetworkEdge[]
  hub_agents: number[]
}

export interface HealthResponse {
  status: string
  version: string
}

export interface ErrorResponse {
  detail: string
  error_code?: string
}
