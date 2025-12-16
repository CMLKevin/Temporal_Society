import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronDown } from 'lucide-react'
import { getArchetypeConfig } from '../../lib/archetypes'
import { cn } from '../../lib/utils'

interface ArchetypeData {
  name: string
  description: string
  moodBaseline: number
  volatility: number
  stressSensitivity: number
  susceptibility: number
  influence: number
}

// Archetype data with behavioral parameters
const ARCHETYPE_DATA: ArchetypeData[] = [
  { name: 'Optimistic Engager', description: 'Positive, active, quick to share good news', moodBaseline: 0.4, volatility: 0.3, stressSensitivity: 0.3, susceptibility: 0.5, influence: 0.6 },
  { name: 'Anxious Observer', description: 'Worried, attentive to threats, slow to recover', moodBaseline: -0.1, volatility: 0.5, stressSensitivity: 0.8, susceptibility: 0.7, influence: 0.3 },
  { name: 'Steady Professional', description: 'Measured, low volatility, reference-dependent', moodBaseline: 0.1, volatility: 0.2, stressSensitivity: 0.4, susceptibility: 0.4, influence: 0.5 },
  { name: 'Reactive Amplifier', description: 'High influence, high volatility, spreads sentiment', moodBaseline: 0.0, volatility: 0.7, stressSensitivity: 0.5, susceptibility: 0.5, influence: 0.8 },
  { name: 'Skeptical Analyst', description: 'Questions everything, slow to shift, low susceptibility', moodBaseline: 0.0, volatility: 0.2, stressSensitivity: 0.3, susceptibility: 0.2, influence: 0.4 },
  { name: 'Empathetic Connector', description: 'High susceptibility, absorbs network mood', moodBaseline: 0.2, volatility: 0.4, stressSensitivity: 0.6, susceptibility: 0.8, influence: 0.6 },
  { name: 'Disengaged Lurker', description: 'Low influence, low susceptibility, minimal reaction', moodBaseline: 0.0, volatility: 0.1, stressSensitivity: 0.2, susceptibility: 0.1, influence: 0.1 },
  { name: 'Passionate Advocate', description: 'Strong opinions, high influence, polarizing', moodBaseline: 0.0, volatility: 0.6, stressSensitivity: 0.5, susceptibility: 0.3, influence: 0.9 },
  { name: 'Pragmatic Realist', description: 'Fact-focused, practical, assesses situations objectively', moodBaseline: 0.0, volatility: 0.25, stressSensitivity: 0.4, susceptibility: 0.35, influence: 0.5 },
  { name: 'Nostalgic Traditionalist', description: 'Values stability, compares to past, resistant to change', moodBaseline: -0.1, volatility: 0.35, stressSensitivity: 0.5, susceptibility: 0.3, influence: 0.4 },
  { name: 'Curious Explorer', description: 'Open-minded, adaptable, seeks diverse perspectives', moodBaseline: 0.25, volatility: 0.4, stressSensitivity: 0.35, susceptibility: 0.6, influence: 0.5 },
  { name: 'Protective Guardian', description: 'Family-focused, community-minded, alert to risks', moodBaseline: 0.15, volatility: 0.45, stressSensitivity: 0.65, susceptibility: 0.5, influence: 0.55 },
  { name: 'Cynical Veteran', description: 'Seen it all, low trust in institutions, expects disappointment', moodBaseline: -0.2, volatility: 0.25, stressSensitivity: 0.35, susceptibility: 0.15, influence: 0.35 },
  { name: 'Hopeful Idealist', description: 'Believes in positive outcomes, resilient optimism, trusting', moodBaseline: 0.35, volatility: 0.35, stressSensitivity: 0.4, susceptibility: 0.55, influence: 0.6 },
  { name: 'Competitive Achiever', description: 'Success-driven, views events as opportunities or threats', moodBaseline: 0.1, volatility: 0.5, stressSensitivity: 0.55, susceptibility: 0.4, influence: 0.65 },
  { name: 'Quiet Contemplator', description: 'Deep thinker, slow to react, forms lasting opinions', moodBaseline: 0.05, volatility: 0.15, stressSensitivity: 0.3, susceptibility: 0.25, influence: 0.3 },
  { name: 'Social Harmonizer', description: 'Seeks consensus, uncomfortable with conflict, peacemaker', moodBaseline: 0.2, volatility: 0.3, stressSensitivity: 0.5, susceptibility: 0.7, influence: 0.45 },
  { name: 'Contrarian Challenger', description: 'Questions mainstream, independent thinker, provocative', moodBaseline: -0.05, volatility: 0.55, stressSensitivity: 0.4, susceptibility: 0.15, influence: 0.7 },
]

interface ParameterBarProps {
  label: string
  value: number
  min?: number
  max?: number
  color?: string
}

function ParameterBar({ label, value, min = 0, max = 1, color = 'bg-primary' }: ParameterBarProps) {
  // Normalize value to 0-100% for display
  const normalizedValue = ((value - min) / (max - min)) * 100
  const displayValue = value.toFixed(2)

  return (
    <div className="flex items-center gap-3">
      <span className="text-sm text-muted-foreground w-32 flex-shrink-0">{label}</span>
      <div className="flex-1 h-2 bg-border rounded-full overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${normalizedValue}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
          className={cn('h-full rounded-full', color)}
        />
      </div>
      <span className="text-sm font-mono text-muted-foreground w-12 text-right">{displayValue}</span>
    </div>
  )
}

export function ArchetypeExplorer() {
  const [selectedArchetype, setSelectedArchetype] = useState<string | null>(null)

  const selectedData = selectedArchetype
    ? ARCHETYPE_DATA.find((a) => a.name === selectedArchetype)
    : null

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-foreground mb-2">The 18 Archetypes</h3>
        <p className="text-sm text-muted-foreground">
          Each archetype represents a distinct behavioral pattern with unique responses to events.
          Click to explore.
        </p>
      </div>

      {/* Archetype Grid */}
      <div className="grid grid-cols-6 gap-2">
        {ARCHETYPE_DATA.map((archetype) => {
          const config = getArchetypeConfig(archetype.name)
          const Icon = config.icon
          const isSelected = selectedArchetype === archetype.name

          return (
            <motion.button
              key={archetype.name}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() =>
                setSelectedArchetype(isSelected ? null : archetype.name)
              }
              className={cn(
                'aspect-square rounded-lg flex items-center justify-center transition-all border-2',
                isSelected
                  ? 'border-foreground shadow-md'
                  : 'border-transparent hover:border-border'
              )}
              style={{
                backgroundColor: isSelected ? config.color : `${config.color}20`,
              }}
              title={archetype.name}
            >
              <Icon
                className="w-6 h-6"
                style={{ color: isSelected ? 'white' : config.color }}
              />
            </motion.button>
          )
        })}
      </div>

      {/* Selected Archetype Details */}
      <AnimatePresence>
        {selectedData && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="overflow-hidden"
          >
            <div
              className="p-6 rounded-lg border-2"
              style={{
                borderColor: getArchetypeConfig(selectedData.name).color,
                backgroundColor: `${getArchetypeConfig(selectedData.name).color}10`,
              }}
            >
              <div className="flex items-start gap-4 mb-6">
                <div
                  className="w-12 h-12 rounded-lg flex items-center justify-center"
                  style={{
                    backgroundColor: getArchetypeConfig(selectedData.name).color,
                  }}
                >
                  {(() => {
                    const Icon = getArchetypeConfig(selectedData.name).icon
                    return <Icon className="w-6 h-6 text-white" />
                  })()}
                </div>
                <div>
                  <h4 className="font-bold text-foreground text-lg">
                    {selectedData.name}
                  </h4>
                  <p className="text-muted-foreground">{selectedData.description}</p>
                </div>
              </div>

              <div className="space-y-3">
                <ParameterBar
                  label="Mood Baseline"
                  value={selectedData.moodBaseline}
                  min={-1}
                  max={1}
                  color="bg-blue-500"
                />
                <ParameterBar
                  label="Volatility"
                  value={selectedData.volatility}
                  color="bg-amber-500"
                />
                <ParameterBar
                  label="Stress Sensitivity"
                  value={selectedData.stressSensitivity}
                  color="bg-red-500"
                />
                <ParameterBar
                  label="Susceptibility"
                  value={selectedData.susceptibility}
                  color="bg-purple-500"
                />
                <ParameterBar
                  label="Influence"
                  value={selectedData.influence}
                  color="bg-emerald-500"
                />
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {!selectedArchetype && (
        <p className="text-center text-sm text-muted-foreground py-4">
          <ChevronDown className="w-4 h-4 inline mr-1" />
          Click an archetype above to see details
        </p>
      )}
    </div>
  )
}
