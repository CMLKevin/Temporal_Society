import { Check } from 'lucide-react'
import { cn } from '../../lib/utils'
import { PRESET_SCENARIOS, CATEGORY_COLORS, type PresetScenario } from '../../lib/presets'

interface PresetSelectorProps {
  selectedId?: string
  onSelect: (preset: PresetScenario) => void
}

export function PresetSelector({ selectedId, onSelect }: PresetSelectorProps) {
  return (
    <div className="space-y-4">
      <div className="text-center">
        <p className="text-sm text-muted-foreground">
          Choose a preset or write your own below
        </p>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        {PRESET_SCENARIOS.map((preset) => {
          const Icon = preset.icon
          const isSelected = selectedId === preset.id
          const categoryStyle = CATEGORY_COLORS[preset.category]

          return (
            <button
              key={preset.id}
              type="button"
              onClick={() => onSelect(preset)}
              className={cn(
                'relative p-4 rounded-lg border text-left transition-colors',
                'hover:bg-accent/5',
                isSelected
                  ? 'border-primary bg-accent/10'
                  : 'border-border hover:border-primary/50'
              )}
            >
              {/* Category indicator */}
              <div
                className={cn(
                  'inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-xs font-medium mb-2',
                  categoryStyle
                )}
              >
                <Icon className="h-3 w-3" />
                <span className="capitalize">{preset.category}</span>
              </div>

              {/* Title and description */}
              <h4 className="font-medium text-sm">{preset.name}</h4>
              <p className="text-xs text-muted-foreground mt-0.5 line-clamp-2">{preset.description}</p>

              {/* Selected indicator */}
              {isSelected && (
                <div className="absolute -top-1 -right-1 h-5 w-5 bg-primary rounded-full flex items-center justify-center">
                  <Check className="h-3 w-3 text-primary-foreground" />
                </div>
              )}
            </button>
          )
        })}
      </div>

      <div className="relative">
        <div className="absolute inset-0 flex items-center">
          <span className="w-full border-t" />
        </div>
        <div className="relative flex justify-center text-xs uppercase">
          <span className="bg-card px-3 text-muted-foreground font-medium">
            or write your own
          </span>
        </div>
      </div>
    </div>
  )
}
