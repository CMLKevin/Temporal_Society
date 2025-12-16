import { motion } from 'framer-motion'
import { Quote } from 'lucide-react'
import { Card, CardContent } from '../common/Card'
import { Badge } from '../common/Badge'
import { getArchetypeConfig } from '../../lib/archetypes'
import type { InterviewResponse } from '../../api/types'

interface InterviewResponseCardProps {
  interview: InterviewResponse
  index?: number
}

export function InterviewResponseCard({
  interview,
  index = 0,
}: InterviewResponseCardProps) {
  const archetype = getArchetypeConfig(interview.archetype)

  // Convert mood from [-1, 1] to percentage [0, 100]
  const moodPercentage = ((interview.mood + 1) / 2) * 100

  // Stress level (0-1) to dots (1-3)
  const stressLevel =
    interview.stress < 0.33 ? 1 : interview.stress < 0.66 ? 2 : 3

  const moodLabel =
    interview.mood > 0.3
      ? 'Positive'
      : interview.mood < -0.3
      ? 'Negative'
      : 'Neutral'

  const moodColor =
    interview.mood > 0.3
      ? 'text-emerald-500'
      : interview.mood < -0.3
      ? 'text-red-500'
      : 'text-muted-foreground'

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.1 }}
    >
      <Card
        className="relative overflow-hidden transition-colors hover:bg-accent/5"
        style={{
          borderLeftWidth: '4px',
          borderLeftColor: archetype.color,
        }}
      >
        <CardContent className="p-5">
          {/* Header */}
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-3">
              <Badge archetype={interview.archetype} size="md" />
              <div>
                <p className="text-xs text-muted-foreground">
                  Persona #{interview.persona_id}
                </p>
              </div>
            </div>
          </div>

          {/* Mood & Stress Indicators */}
          <div className="flex items-center gap-6 mb-4">
            {/* Mood Bar */}
            <div className="flex-1">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs text-muted-foreground">Mood</span>
                <span className={`text-xs font-medium ${moodColor}`}>
                  {moodLabel} ({interview.mood > 0 ? '+' : ''}
                  {interview.mood.toFixed(2)})
                </span>
              </div>
              <div className="relative h-2 bg-gradient-to-r from-red-500 via-border to-emerald-500 rounded-full">
                <motion.div
                  initial={{ left: '50%' }}
                  animate={{ left: `${moodPercentage}%` }}
                  transition={{ duration: 0.5, ease: 'easeOut' }}
                  className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2"
                >
                  <div className="w-4 h-4 rounded-full bg-card border-2 border-foreground shadow-md" />
                </motion.div>
              </div>
            </div>

            {/* Stress Dots */}
            <div>
              <span className="text-xs text-muted-foreground block mb-1">Stress</span>
              <div className="flex gap-1">
                {[1, 2, 3].map((level) => (
                  <motion.div
                    key={level}
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ duration: 0.3, delay: level * 0.1 }}
                    className={`w-3 h-3 rounded-full ${
                      level <= stressLevel
                        ? level === 3
                          ? 'bg-red-500'
                          : level === 2
                          ? 'bg-amber-500'
                          : 'bg-emerald-500'
                        : 'bg-border'
                    }`}
                  />
                ))}
              </div>
            </div>
          </div>

          {/* Quote */}
          <div className="relative">
            <Quote
              className="absolute -top-1 -left-1 w-6 h-6 text-primary/30"
              fill="currentColor"
            />
            <blockquote className="pl-6 text-muted-foreground text-sm leading-relaxed italic">
              "{interview.response}"
            </blockquote>
          </div>
        </CardContent>

        {/* Decorative corner accent */}
        <div
          className="absolute top-0 right-0 w-16 h-16 opacity-10"
          style={{
            background: `linear-gradient(135deg, ${archetype.color} 0%, transparent 70%)`,
          }}
        />
      </Card>
    </motion.div>
  )
}
