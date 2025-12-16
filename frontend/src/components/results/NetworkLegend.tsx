import { ARCHETYPES } from '../../lib/archetypes'
import { cn } from '../../lib/utils'

interface NetworkLegendProps {
  className?: string
}

export function NetworkLegend({ className }: NetworkLegendProps) {
  const archetypeEntries = Object.entries(ARCHETYPES)

  return (
    <div className={cn('space-y-4', className)}>
      {/* Archetype colors grid */}
      <div>
        <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-2">
          Archetypes
        </h4>
        <div className="flex flex-wrap gap-2">
          {archetypeEntries.map(([name, config]) => {
            const Icon = config.icon
            return (
              <div
                key={name}
                className="flex items-center gap-1.5 px-2 py-1 rounded-lg text-xs"
                style={{ backgroundColor: config.color + '20' }}
                title={config.description}
              >
                <Icon className="w-3 h-3" style={{ color: config.color }} />
                <span className="text-muted-foreground hidden sm:inline">
                  {name.split(' ')[0]}
                </span>
              </div>
            )
          })}
        </div>
      </div>

      {/* Visual indicators */}
      <div className="flex flex-wrap gap-6 text-xs text-muted-foreground">
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1">
            <div className="w-3 h-3 rounded-full bg-muted-foreground" />
            <span className="text-muted-foreground">→</span>
            <div className="w-5 h-5 rounded-full bg-muted-foreground" />
          </div>
          <span>Size = Influence</span>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1">
            <div className="w-4 h-4 rounded-full bg-emerald-500/30 border-2 border-emerald-500" />
            <span className="text-muted-foreground">/</span>
            <div className="w-4 h-4 rounded-full bg-red-500/30 border-2 border-red-500" />
          </div>
          <span>Glow = Mood (+/-)</span>
        </div>

        <div className="flex items-center gap-2">
          <div className="w-4 h-4 flex items-center justify-center">
            <div className="w-2 h-2 bg-amber-400 transform rotate-45" />
          </div>
          <span>Hub Node</span>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex items-center gap-0.5">
            <div className="w-1.5 h-1.5 rounded-full bg-primary" />
            <div className="w-1 h-1 rounded-full bg-primary/70" />
            <div className="w-0.5 h-0.5 rounded-full bg-primary/50" />
          </div>
          <span>Influence Flow</span>
        </div>
      </div>
    </div>
  )
}
