import { useMemo } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, Minus, ArrowRight } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../common/Card'
import { SENTIMENT_COLORS } from '../../lib/constants'
import type { SentimentResult } from '../../api/types'

interface SentimentSummaryCardProps {
  title: string
  eventLabel: string
  result: SentimentResult
  className?: string
}

const SENTIMENT_LABELS: Record<string, string> = {
  very_negative: 'Very Negative',
  negative: 'Negative',
  neutral: 'Neutral',
  positive: 'Positive',
  very_positive: 'Very Positive',
}

const SENTIMENT_ORDER = ['very_negative', 'negative', 'neutral', 'positive', 'very_positive']

export function SentimentSummaryCard({
  title,
  eventLabel,
  result,
  className,
}: SentimentSummaryCardProps) {
  const distribution = useMemo(() => {
    return SENTIMENT_ORDER.map((key) => ({
      key,
      label: SENTIMENT_LABELS[key],
      value: result.distribution[key as keyof typeof result.distribution] ?? 0,
      color: SENTIMENT_COLORS[key as keyof typeof SENTIMENT_COLORS],
    }))
  }, [result.distribution])

  const total = useMemo(
    () => distribution.reduce((sum, d) => sum + d.value, 0),
    [distribution]
  )

  const shiftDirection = result.shift?.direction ?? 'neutral'
  const netShift = result.metrics.net_shift ?? 0

  const ShiftIcon =
    shiftDirection === 'positive'
      ? TrendingUp
      : shiftDirection === 'negative'
      ? TrendingDown
      : Minus

  const shiftColor =
    shiftDirection === 'positive'
      ? 'text-emerald-500 bg-emerald-500/10'
      : shiftDirection === 'negative'
      ? 'text-red-500 bg-red-500/10'
      : 'text-muted-foreground bg-muted'

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className={className}
    >
      <Card className="h-full">
        <CardHeader>
          <div className="flex items-start justify-between">
            <div>
              <CardTitle>{title}</CardTitle>
              <CardDescription>{eventLabel}</CardDescription>
            </div>
            <div
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium ${shiftColor}`}
            >
              <ShiftIcon className="w-4 h-4" />
              <span className="capitalize">{shiftDirection}</span>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Distribution Bar */}
          <div>
            <div className="flex h-4 rounded-full overflow-hidden bg-muted">
              {distribution.map((segment, i) => (
                <motion.div
                  key={segment.key}
                  initial={{ width: 0 }}
                  animate={{ width: `${(segment.value / total) * 100}%` }}
                  transition={{ duration: 0.8, delay: i * 0.1, ease: 'easeOut' }}
                  className="relative group"
                  style={{ backgroundColor: segment.color }}
                >
                  {/* Tooltip */}
                  <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                    <div className="bg-popover text-popover-foreground text-xs rounded-lg px-2 py-1 whitespace-nowrap border border-border shadow-md">
                      {segment.label}: {((segment.value / total) * 100).toFixed(1)}%
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>

            {/* Legend */}
            <div className="flex flex-wrap gap-3 mt-3">
              {distribution.map((segment) => (
                <div key={segment.key} className="flex items-center gap-1.5">
                  <div
                    className="w-2.5 h-2.5 rounded-full"
                    style={{ backgroundColor: segment.color }}
                  />
                  <span className="text-xs text-muted-foreground">
                    {segment.label} ({((segment.value / total) * 100).toFixed(0)}%)
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Metrics */}
          <div className="grid grid-cols-2 gap-4">
            <MetricCard
              label="Mean Mood"
              value={result.metrics.mean_mood}
              format="signed"
            />
            <MetricCard
              label="Mean Stress"
              value={result.metrics.mean_stress}
              format="decimal"
            />
            <MetricCard
              label="Net Shift"
              value={netShift}
              format="signed"
              highlight={shiftDirection !== 'neutral'}
            />
            <MetricCard
              label="Polarization"
              value={result.metrics.polarization ?? 0}
              format="decimal"
            />
          </div>

          {/* Summary */}
          <div className="border-t border-border pt-4">
            <h4 className="text-sm font-semibold text-foreground mb-2 flex items-center gap-2">
              <ArrowRight className="w-4 h-4 text-primary" />
              AI Analysis
            </h4>
            <p className="text-sm text-muted-foreground leading-relaxed">
              {result.summary}
            </p>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

interface MetricCardProps {
  label: string
  value: number
  format: 'signed' | 'decimal' | 'percent'
  highlight?: boolean
}

function MetricCard({ label, value, format, highlight = false }: MetricCardProps) {
  const formattedValue = useMemo(() => {
    switch (format) {
      case 'signed':
        return `${value >= 0 ? '+' : ''}${value.toFixed(3)}`
      case 'percent':
        return `${(value * 100).toFixed(1)}%`
      default:
        return value.toFixed(3)
    }
  }, [value, format])

  const valueColor =
    format === 'signed'
      ? value > 0
        ? 'text-emerald-500'
        : value < 0
        ? 'text-red-500'
        : 'text-muted-foreground'
      : 'text-foreground'

  return (
    <div
      className={`p-3 rounded-lg ${
        highlight ? 'bg-primary/10 border border-primary/20' : 'bg-muted'
      }`}
    >
      <p className="text-xs text-muted-foreground mb-1">{label}</p>
      <motion.p
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.3 }}
        className={`text-lg font-bold ${valueColor}`}
      >
        {formattedValue}
      </motion.p>
    </div>
  )
}
