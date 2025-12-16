import { useCallback, useMemo } from 'react'
import { cn } from '../../lib/utils'

interface TimeSliderProps {
  value: number
  onChange: (value: number) => void
  min?: number
  max?: number
  label?: string
}

const SNAP_POINTS = [1, 3, 7, 14, 21, 30]

export function TimeSlider({
  value,
  onChange,
  min = 1,
  max = 30,
  label = 'Time Between Events',
}: TimeSliderProps) {
  const percentage = useMemo(() => {
    return ((value - min) / (max - min)) * 100
  }, [value, min, max])

  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const newValue = parseInt(e.target.value, 10)
      onChange(newValue)
    },
    [onChange]
  )

  const snapToPoint = useCallback(
    (point: number) => {
      onChange(point)
    },
    [onChange]
  )

  const getSnapPointPosition = (point: number) => {
    return ((point - min) / (max - min)) * 100
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <label className="text-sm font-medium leading-none">{label}</label>
        <div className="flex items-baseline gap-1">
          <span className="text-2xl font-semibold tabular-nums">{value}</span>
          <span className="text-sm text-muted-foreground">
            {value === 1 ? 'day' : 'days'}
          </span>
        </div>
      </div>

      <div className="relative pt-2 pb-6">
        {/* Track background */}
        <div className="absolute top-1/2 left-0 right-0 h-2 -translate-y-1/2 rounded-full bg-secondary" />

        {/* Filled track */}
        <div
          className="absolute top-1/2 left-0 h-2 -translate-y-1/2 rounded-full bg-primary"
          style={{ width: `${percentage}%` }}
        />

        {/* Snap point markers */}
        {SNAP_POINTS.map((point) => {
          const isActive = value >= point
          const isCurrent = value === point
          return (
            <button
              key={point}
              type="button"
              onClick={() => snapToPoint(point)}
              className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 z-10"
              style={{ left: `${getSnapPointPosition(point)}%` }}
            >
              <div
                className={cn(
                  'h-3 w-3 rounded-full border-2 transition-colors',
                  isCurrent
                    ? 'bg-primary border-primary'
                    : isActive
                    ? 'bg-primary/80 border-primary/80'
                    : 'bg-background border-muted-foreground/50 hover:border-primary'
                )}
              />
            </button>
          )
        })}

        {/* Hidden range input for accessibility and dragging */}
        <input
          type="range"
          min={min}
          max={max}
          value={value}
          onChange={handleChange}
          className="absolute top-1/2 left-0 right-0 -translate-y-1/2 w-full h-8 opacity-0 cursor-pointer z-20"
        />

        {/* Custom thumb */}
        <div
          className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 pointer-events-none z-15"
          style={{ left: `${percentage}%` }}
        >
          <div className="h-5 w-5 rounded-full bg-background border-2 border-primary shadow" />
        </div>

        {/* Snap point labels */}
        <div className="absolute top-full left-0 right-0 mt-2">
          {SNAP_POINTS.map((point) => (
            <button
              key={point}
              type="button"
              onClick={() => snapToPoint(point)}
              className={cn(
                'absolute -translate-x-1/2 text-xs transition-colors',
                value === point
                  ? 'text-foreground font-medium'
                  : 'text-muted-foreground hover:text-foreground'
              )}
              style={{ left: `${getSnapPointPosition(point)}%` }}
            >
              {point}d
            </button>
          ))}
        </div>
      </div>

      {/* Quick select buttons */}
      <div className="flex flex-wrap gap-2 justify-center">
        {SNAP_POINTS.map((point) => (
          <button
            key={point}
            type="button"
            onClick={() => snapToPoint(point)}
            className={cn(
              'inline-flex items-center justify-center rounded-md px-3 py-1.5 text-sm font-medium transition-colors',
              'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2',
              value === point
                ? 'bg-primary text-primary-foreground'
                : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'
            )}
          >
            {point} {point === 1 ? 'day' : 'days'}
          </button>
        ))}
      </div>
    </div>
  )
}
