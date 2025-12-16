export const API_BASE_URL = import.meta.env.VITE_API_URL || ''

export const TIME_SNAP_POINTS = [1, 3, 7, 14, 21, 30]

export const VALIDATION = {
  EVENT_MIN_LENGTH: 20,
  EVENT_MAX_LENGTH: 500,
  QUESTION_MIN_LENGTH: 10,
  QUESTION_MAX_LENGTH: 200,
  DAYS_MIN: 1,
  DAYS_MAX: 30,
}

export const EXAMPLES = {
  eventA: [
    "A major tech company announces 10,000 layoffs affecting the local economy",
    "Government announces a surprise tax increase affecting the middle class",
    "A famous influencer with millions of followers endorses a controversial political position",
    "Breaking news reveals a major data breach affecting 50 million users",
  ],
  eventB: [
    "The same company announces a new AI product that could create 5,000 jobs",
    "New study shows housing prices will continue rising for the next decade",
    "A major news outlet publishes an investigation debunking the influencer's claims",
    "The company announces enhanced security measures and free credit monitoring",
  ],
  questions: [
    "How do you feel about the tech industry's future?",
    "What are your plans for the next year?",
    "What sources do you trust for information?",
    "How has your outlook on life changed recently?",
  ],
}

export const SENTIMENT_COLORS = {
  very_negative: '#EF4444',
  negative: '#F97316',
  neutral: '#A3A3A3',
  positive: '#22C55E',
  very_positive: '#10B981',
}

export const CHART_COLORS = {
  mood: '#F97316',
  moodArea: 'rgba(249, 115, 22, 0.2)',
  stress: '#EF4444',
  stressArea: 'rgba(239, 68, 68, 0.1)',
  grid: '#E5E5E5',
  event: '#262626',
  eventA: '#3B82F6',
  eventB: '#8B5CF6',
}
