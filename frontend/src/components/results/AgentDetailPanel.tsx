import { motion } from 'framer-motion'
import { X } from 'lucide-react'
import { getArchetypeConfig } from '../../lib/archetypes'
import type { AgentState } from '../../api/types'

interface AgentDetailPanelProps {
  agent: AgentState
  neighbors: AgentState[]
  onClose: () => void
}

// Progress bar for parameters
function ParamBar({
  label,
  value,
  min = 0,
  max = 1,
  color = 'bg-primary',
  showSign = false,
}: {
  label: string
  value: number
  min?: number
  max?: number
  color?: string
  showSign?: boolean
}) {
  // Normalize value to 0-100 percentage
  const percentage = ((value - min) / (max - min)) * 100

  const displayValue = showSign && value >= 0 ? `+${value.toFixed(2)}` : value.toFixed(2)

  return (
    <div className="flex items-center gap-3">
      <span className="text-xs text-muted-foreground w-24 flex-shrink-0">{label}</span>
      <div className="flex-1 h-2 bg-border rounded-full overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${Math.max(0, Math.min(100, percentage))}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
          className={`h-full ${color} rounded-full`}
        />
      </div>
      <span className="text-xs font-medium text-muted-foreground w-12 text-right">
        {displayValue}
      </span>
    </div>
  )
}

// Mood-specific bar that changes color
function MoodBar({ value }: { value: number }) {
  const color = value >= 0 ? 'bg-emerald-500' : 'bg-red-500'
  const displayValue = value >= 0 ? `+${value.toFixed(2)}` : value.toFixed(2)

  return (
    <div className="flex items-center gap-3">
      <span className="text-xs text-muted-foreground w-24 flex-shrink-0">Mood</span>
      <div className="flex-1 h-2 bg-border rounded-full overflow-hidden relative">
        {/* Center line */}
        <div className="absolute left-1/2 top-0 bottom-0 w-px bg-muted-foreground/30" />
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${Math.abs(value) * 50}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
          className={`h-full ${color} rounded-full absolute ${value >= 0 ? 'left-1/2' : 'right-1/2'}`}
          style={value < 0 ? { right: '50%' } : { left: '50%' }}
        />
      </div>
      <span className="text-xs font-medium text-muted-foreground w-12 text-right">
        {displayValue}
      </span>
    </div>
  )
}

export function AgentDetailPanel({ agent, neighbors, onClose }: AgentDetailPanelProps) {
  const archetypeConfig = getArchetypeConfig(agent.archetype)
  const Icon = archetypeConfig.icon

  return (
    <motion.div
      initial={{ opacity: 0, x: 300 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 300 }}
      transition={{ type: 'spring', damping: 25, stiffness: 300 }}
      className="fixed right-4 top-1/2 -translate-y-1/2 w-80 bg-card rounded-xl shadow-lg border border-border overflow-hidden z-50"
    >
      {/* Header */}
      <div
        className="px-4 py-3 border-b border-border"
        style={{ borderBottomColor: archetypeConfig.color + '40' }}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div
              className="w-8 h-8 rounded-lg flex items-center justify-center"
              style={{ backgroundColor: archetypeConfig.color + '20' }}
            >
              <Icon className="w-4 h-4" style={{ color: archetypeConfig.color }} />
            </div>
            <div>
              <h3 className="font-semibold text-card-foreground">Agent #{agent.id}</h3>
              <p className="text-xs text-muted-foreground">{agent.archetype}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-muted-foreground hover:text-foreground hover:bg-accent rounded-lg transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="p-4 space-y-5">
        {/* Current State Section */}
        <div>
          <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-3">
            Current State
          </h4>
          <div className="space-y-2.5">
            <MoodBar value={agent.mood} />
            <ParamBar
              label="Stress"
              value={agent.stress}
              color={agent.stress > 0.6 ? 'bg-red-500' : agent.stress > 0.3 ? 'bg-amber-500' : 'bg-emerald-500'}
            />
            <ParamBar
              label="Reference"
              value={agent.reference_point}
              min={-1}
              max={1}
              color="bg-violet-500"
              showSign
            />
          </div>
        </div>

        {/* Traits Section */}
        <div>
          <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-3">
            Personality Traits
          </h4>
          <div className="space-y-2.5">
            <ParamBar label="Volatility" value={agent.mood_volatility} color="bg-orange-500" />
            <ParamBar label="Susceptibility" value={agent.susceptibility} color="bg-pink-500" />
            <ParamBar label="Influence" value={agent.influence} color="bg-blue-500" />
            <ParamBar label="Centrality" value={agent.network_position} color="bg-indigo-500" />
          </div>
        </div>

        {/* Connections Section */}
        <div>
          <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-3">
            Network Connections
          </h4>
          <div className="bg-muted rounded-lg p-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">
                {neighbors.length} neighbor{neighbors.length !== 1 ? 's' : ''}
              </span>
              {agent.network_position > 0.7 && (
                <span className="text-xs bg-amber-500/20 text-amber-500 px-2 py-0.5 rounded-full font-medium">
                  Hub
                </span>
              )}
            </div>
            {neighbors.length > 0 && (
              <div className="flex flex-wrap gap-1.5 mt-2">
                {neighbors.slice(0, 10).map(n => (
                  <span
                    key={n.id}
                    className="text-xs px-2 py-0.5 rounded-full"
                    style={{
                      backgroundColor: getArchetypeConfig(n.archetype).color + '30',
                      color: getArchetypeConfig(n.archetype).color,
                    }}
                  >
                    #{n.id}
                  </span>
                ))}
                {neighbors.length > 10 && (
                  <span className="text-xs text-muted-foreground px-2 py-0.5">
                    +{neighbors.length - 10} more
                  </span>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Resilience Type */}
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Resilience Type</span>
          <span className="font-medium text-muted-foreground capitalize">
            {agent.resilience_type}
          </span>
        </div>
      </div>
    </motion.div>
  )
}
