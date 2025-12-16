import { cn } from '../../lib/utils'

type TimePoint = 'after_a' | 'after_b'

interface TimePointSelectorProps {
  value: TimePoint
  onChange: (value: TimePoint) => void
  className?: string
}

export function TimePointSelector({ value, onChange, className }: TimePointSelectorProps) {
  return (
    <div className={cn('inline-flex h-9 items-center justify-center rounded-lg bg-muted p-1 text-muted-foreground', className)}>
      <button
        type="button"
        onClick={() => onChange('after_a')}
        className={cn(
          'inline-flex items-center justify-center whitespace-nowrap rounded-md px-3 py-1 text-sm font-medium ring-offset-background transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50',
          value === 'after_a'
            ? 'bg-background text-foreground shadow'
            : 'hover:bg-background/50 hover:text-foreground'
        )}
      >
        After Event A
      </button>
      <button
        type="button"
        onClick={() => onChange('after_b')}
        className={cn(
          'inline-flex items-center justify-center whitespace-nowrap rounded-md px-3 py-1 text-sm font-medium ring-offset-background transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50',
          value === 'after_b'
            ? 'bg-background text-foreground shadow'
            : 'hover:bg-background/50 hover:text-foreground'
        )}
      >
        After Event B
      </button>
    </div>
  )
}
