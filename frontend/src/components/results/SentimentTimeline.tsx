import { useMemo } from 'react'
import { motion } from 'framer-motion'
import {
  ComposedChart,
  Area,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  Legend,
} from 'recharts'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../common/Card'
import { CHART_COLORS } from '../../lib/constants'
import type { TimelineData, EventMarker } from '../../api/types'

interface SentimentTimelineProps {
  data: TimelineData
  className?: string
}

interface ChartDataPoint {
  day: number
  mood: number
  moodUpper: number
  moodLower: number
  stress: number
}

export function SentimentTimeline({ data, className }: SentimentTimelineProps) {
  const chartData = useMemo<ChartDataPoint[]>(() => {
    return data.days.map((day, i) => ({
      day,
      mood: data.mean_mood[i],
      moodUpper: data.mean_mood[i] + data.mood_std[i],
      moodLower: data.mean_mood[i] - data.mood_std[i],
      stress: data.mean_stress[i],
    }))
  }, [data])

  const eventMarkers = useMemo(() => {
    return data.events.filter((e) => e.type === 'event_a' || e.type === 'event_b')
  }, [data.events])

  const moodTrend = useMemo(() => {
    if (chartData.length < 2) return 'neutral'
    const start = chartData[0].mood
    const end = chartData[chartData.length - 1].mood
    if (end > start + 0.1) return 'positive'
    if (end < start - 0.1) return 'negative'
    return 'neutral'
  }, [chartData])

  const TrendIcon =
    moodTrend === 'positive'
      ? TrendingUp
      : moodTrend === 'negative'
      ? TrendingDown
      : Minus

  const trendColor =
    moodTrend === 'positive'
      ? 'text-emerald-500'
      : moodTrend === 'negative'
      ? 'text-red-500'
      : 'text-muted-foreground'

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className={className}
    >
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Sentiment Timeline</CardTitle>
              <CardDescription>Population mood and stress over time</CardDescription>
            </div>
            <div className={`flex items-center gap-2 ${trendColor}`}>
              <TrendIcon className="w-5 h-5" />
              <span className="text-sm font-medium capitalize">{moodTrend} trend</span>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="moodGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={CHART_COLORS.mood} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={CHART_COLORS.mood} stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="moodBandGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={CHART_COLORS.mood} stopOpacity={0.15} />
                    <stop offset="95%" stopColor={CHART_COLORS.mood} stopOpacity={0.05} />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="hsl(var(--border))"
                  vertical={false}
                />

                <XAxis
                  dataKey="day"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 12 }}
                  tickFormatter={(day) => `Day ${day}`}
                />

                <YAxis
                  domain={[-1, 1]}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 12 }}
                  tickFormatter={(val) => val.toFixed(1)}
                />

                <Tooltip content={<CustomTooltip events={eventMarkers} />} />

                <Legend
                  verticalAlign="top"
                  height={36}
                  content={<CustomLegend />}
                />

                {/* Standard deviation band */}
                <Area
                  type="monotone"
                  dataKey="moodUpper"
                  stroke="none"
                  fill="url(#moodBandGradient)"
                  isAnimationActive={true}
                  animationDuration={1500}
                />
                <Area
                  type="monotone"
                  dataKey="moodLower"
                  stroke="none"
                  fill="hsl(var(--card))"
                  isAnimationActive={true}
                  animationDuration={1500}
                />

                {/* Mood line with gradient fill */}
                <Area
                  type="monotone"
                  dataKey="mood"
                  stroke={CHART_COLORS.mood}
                  strokeWidth={3}
                  fill="url(#moodGradient)"
                  isAnimationActive={true}
                  animationDuration={1500}
                  animationEasing="ease-out"
                />

                {/* Stress line */}
                <Line
                  type="monotone"
                  dataKey="stress"
                  stroke={CHART_COLORS.stress}
                  strokeWidth={2}
                  strokeDasharray="5 5"
                  dot={false}
                  isAnimationActive={true}
                  animationDuration={1500}
                  animationEasing="ease-out"
                />

                {/* Event markers */}
                {eventMarkers.map((event, i) => (
                  <ReferenceLine
                    key={i}
                    x={event.day}
                    stroke={event.type === 'event_a' ? CHART_COLORS.eventA : CHART_COLORS.eventB}
                    strokeWidth={2}
                    strokeDasharray="4 4"
                    label={{
                      value: event.label,
                      position: 'top',
                      fill: event.type === 'event_a' ? CHART_COLORS.eventA : CHART_COLORS.eventB,
                      fontSize: 12,
                      fontWeight: 600,
                    }}
                  />
                ))}

                {/* Zero baseline */}
                <ReferenceLine y={0} stroke="hsl(var(--border))" strokeWidth={1} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

interface CustomTooltipProps {
  active?: boolean
  payload?: Array<{ value: number; dataKey: string }>
  label?: number
  events: EventMarker[]
}

function CustomTooltip({ active, payload, label, events }: CustomTooltipProps) {
  if (!active || !payload) return null

  const eventAtDay = events.find((e) => e.day === label)
  const mood = payload.find((p) => p.dataKey === 'mood')?.value ?? 0
  const stress = payload.find((p) => p.dataKey === 'stress')?.value ?? 0

  return (
    <div className="bg-popover border border-border rounded-lg p-3 shadow-md">
      <p className="font-semibold text-popover-foreground mb-2">Day {label}</p>
      {eventAtDay && (
        <p className="text-xs font-medium text-primary mb-2">
          {eventAtDay.label}
        </p>
      )}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <div
            className="w-3 h-3 rounded-full"
            style={{ backgroundColor: CHART_COLORS.mood }}
          />
          <span className="text-sm text-muted-foreground">Mood:</span>
          <span
            className={`text-sm font-semibold ${
              mood > 0 ? 'text-emerald-500' : mood < 0 ? 'text-red-500' : 'text-muted-foreground'
            }`}
          >
            {mood > 0 ? '+' : ''}
            {mood.toFixed(3)}
          </span>
        </div>
        <div className="flex items-center gap-2">
          <div
            className="w-3 h-3 rounded-full"
            style={{ backgroundColor: CHART_COLORS.stress }}
          />
          <span className="text-sm text-muted-foreground">Stress:</span>
          <span className="text-sm font-semibold text-popover-foreground">
            {stress.toFixed(3)}
          </span>
        </div>
      </div>
    </div>
  )
}

function CustomLegend() {
  return (
    <div className="flex justify-center gap-6 mb-2">
      <div className="flex items-center gap-2">
        <div
          className="w-4 h-1 rounded-full"
          style={{ backgroundColor: CHART_COLORS.mood }}
        />
        <span className="text-xs text-muted-foreground">Mood</span>
      </div>
      <div className="flex items-center gap-2">
        <div
          className="w-4 h-0.5 rounded-full"
          style={{
            backgroundColor: CHART_COLORS.stress,
            backgroundImage: `repeating-linear-gradient(90deg, ${CHART_COLORS.stress}, ${CHART_COLORS.stress} 4px, transparent 4px, transparent 8px)`,
          }}
        />
        <span className="text-xs text-muted-foreground">Stress</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="w-4 h-4 rounded bg-primary/20 border border-primary/30" />
        <span className="text-xs text-muted-foreground">Std Dev</span>
      </div>
    </div>
  )
}
