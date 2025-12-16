import { useState, useRef, useEffect } from 'react'
import { ChevronDown, Sparkles } from 'lucide-react'
import { cn } from '../../lib/utils'
import { VALIDATION } from '../../lib/constants'

interface EventInputProps {
  label: string
  value: string
  onChange: (value: string) => void
  placeholder?: string
  maxLength?: number
  minLength?: number
  examples?: string[]
  error?: string
}

export function EventInput({
  label,
  value,
  onChange,
  placeholder = 'Describe the event...',
  maxLength = VALIDATION.EVENT_MAX_LENGTH,
  minLength = VALIDATION.EVENT_MIN_LENGTH,
  examples = [],
  error,
}: EventInputProps) {
  const [showExamples, setShowExamples] = useState(false)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const dropdownRef = useRef<HTMLDivElement>(null)

  const charCount = value.length
  const isNearLimit = charCount > maxLength * 0.8
  const isOverLimit = charCount > maxLength
  const isBelowMin = charCount > 0 && charCount < minLength

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`
    }
  }, [value])

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setShowExamples(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const selectExample = (example: string) => {
    onChange(example)
    setShowExamples(false)
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70">
          {label}
        </label>
        {examples.length > 0 && (
          <div className="relative" ref={dropdownRef}>
            <button
              type="button"
              onClick={() => setShowExamples(!showExamples)}
              className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              <Sparkles className="h-3.5 w-3.5" />
              <span>Examples</span>
              <ChevronDown className={cn('h-3.5 w-3.5 transition-transform', showExamples && 'rotate-180')} />
            </button>
            {showExamples && (
              <div className="absolute right-0 top-full mt-2 w-80 rounded-md border bg-popover p-1 text-popover-foreground shadow-md z-50">
                {examples.map((example, index) => (
                  <button
                    key={index}
                    type="button"
                    onClick={() => selectExample(example)}
                    className="relative flex w-full cursor-pointer select-none items-center rounded-sm px-2 py-1.5 text-sm outline-none hover:bg-accent hover:text-accent-foreground"
                  >
                    {example}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      <div className="relative">
        <textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={placeholder}
          rows={3}
          className={cn(
            'flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background',
            'placeholder:text-muted-foreground',
            'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2',
            'disabled:cursor-not-allowed disabled:opacity-50',
            'resize-none',
            error && 'border-destructive focus-visible:ring-destructive'
          )}
        />

        <div className="absolute bottom-2 right-3">
          <span
            className={cn(
              'text-xs tabular-nums',
              isOverLimit ? 'text-destructive' : isNearLimit ? 'text-amber-500' : 'text-muted-foreground'
            )}
          >
            {charCount}/{maxLength}
          </span>
        </div>
      </div>

      {(error || isBelowMin) && (
        <p className="text-sm text-destructive">
          {error || `Minimum ${minLength} characters required`}
        </p>
      )}
    </div>
  )
}
