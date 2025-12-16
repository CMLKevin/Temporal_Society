import { useState, useCallback, useEffect } from 'react'
import { Play, Loader2, AlertCircle } from 'lucide-react'
import { EventInput } from './EventInput'
import { TimeSlider } from './TimeSlider'
import { PresetSelector } from './PresetSelector'
import { Button } from '../common/Button'
import { Card, CardContent, CardHeader, CardTitle } from '../common/Card'
import { VALIDATION, EXAMPLES } from '../../lib/constants'
import type { PresetScenario } from '../../lib/presets'
import type { SimulationRequest } from '../../api/types'

interface SimulationFormProps {
  onSubmit: (request: SimulationRequest) => void
  isLoading?: boolean
  error?: string | null
  initialPreset?: PresetScenario | null
}

interface FormErrors {
  eventA?: string
  eventB?: string
  question?: string
}

export function SimulationForm({
  onSubmit,
  isLoading = false,
  error = null,
  initialPreset = null,
}: SimulationFormProps) {
  const [eventA, setEventA] = useState('')
  const [eventB, setEventB] = useState('')
  const [daysBetween, setDaysBetween] = useState(14)
  const [question, setQuestion] = useState('')
  const [errors, setErrors] = useState<FormErrors>({})
  const [selectedPresetId, setSelectedPresetId] = useState<string>()

  // Apply initial preset from onboarding
  useEffect(() => {
    if (initialPreset) {
      setEventA(initialPreset.eventA)
      setEventB(initialPreset.eventB)
      setDaysBetween(initialPreset.daysBetween)
      setQuestion(initialPreset.interviewQuestion)
      setSelectedPresetId(initialPreset.id)
      setErrors({})
    }
  }, [initialPreset])

  const handlePresetSelect = useCallback((preset: PresetScenario) => {
    setEventA(preset.eventA)
    setEventB(preset.eventB)
    setDaysBetween(preset.daysBetween)
    setQuestion(preset.interviewQuestion)
    setSelectedPresetId(preset.id)
    setErrors({})
  }, [])

  const handleEventAChange = useCallback((value: string) => {
    setEventA(value)
    setSelectedPresetId(undefined)
  }, [])

  const handleEventBChange = useCallback((value: string) => {
    setEventB(value)
    setSelectedPresetId(undefined)
  }, [])

  const handleQuestionChange = useCallback((value: string) => {
    setQuestion(value)
    setSelectedPresetId(undefined)
  }, [])

  const handleDaysChange = useCallback((value: number) => {
    setDaysBetween(value)
    setSelectedPresetId(undefined)
  }, [])

  const validate = useCallback((): boolean => {
    const newErrors: FormErrors = {}

    if (eventA.length < VALIDATION.EVENT_MIN_LENGTH) {
      newErrors.eventA = `Please describe the event in more detail (at least ${VALIDATION.EVENT_MIN_LENGTH} characters)`
    } else if (eventA.length > VALIDATION.EVENT_MAX_LENGTH) {
      newErrors.eventA = `Event description is too long (maximum ${VALIDATION.EVENT_MAX_LENGTH} characters)`
    }

    if (eventB.length < VALIDATION.EVENT_MIN_LENGTH) {
      newErrors.eventB = `Please describe the second event in more detail (at least ${VALIDATION.EVENT_MIN_LENGTH} characters)`
    } else if (eventB.length > VALIDATION.EVENT_MAX_LENGTH) {
      newErrors.eventB = `Event description is too long (maximum ${VALIDATION.EVENT_MAX_LENGTH} characters)`
    }

    if (question.length < VALIDATION.QUESTION_MIN_LENGTH) {
      newErrors.question = `Interview question needs more detail (at least ${VALIDATION.QUESTION_MIN_LENGTH} characters)`
    } else if (question.length > VALIDATION.QUESTION_MAX_LENGTH) {
      newErrors.question = `Question is too long (maximum ${VALIDATION.QUESTION_MAX_LENGTH} characters)`
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }, [eventA, eventB, question])

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault()

      if (!validate()) return

      onSubmit({
        event_a: eventA,
        event_b: eventB,
        days_between: daysBetween,
        interview_question: question,
      })
    },
    [eventA, eventB, daysBetween, question, validate, onSubmit]
  )

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Preset Selector */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Quick Start</CardTitle>
        </CardHeader>
        <CardContent>
          <PresetSelector
            selectedId={selectedPresetId}
            onSelect={handlePresetSelect}
          />
        </CardContent>
      </Card>

      {/* Event A */}
      <Card>
        <CardContent className="pt-6">
          <EventInput
            label="Event A (Initial Event)"
            value={eventA}
            onChange={handleEventAChange}
            placeholder="Describe the first event that impacts the population..."
            examples={EXAMPLES.eventA}
            error={errors.eventA}
          />
        </CardContent>
      </Card>

      {/* Time Slider */}
      <Card>
        <CardContent className="pt-6">
          <TimeSlider
            value={daysBetween}
            onChange={handleDaysChange}
            label="Time Between Events"
          />
        </CardContent>
      </Card>

      {/* Event B */}
      <Card>
        <CardContent className="pt-6">
          <EventInput
            label="Event B (Follow-up Event)"
            value={eventB}
            onChange={handleEventBChange}
            placeholder="Describe the second event that occurs after the time gap..."
            examples={EXAMPLES.eventB}
            error={errors.eventB}
          />
        </CardContent>
      </Card>

      {/* Interview Question */}
      <Card>
        <CardContent className="pt-6">
          <EventInput
            label="Interview Question"
            value={question}
            onChange={handleQuestionChange}
            placeholder="What question should we ask the simulated population?"
            maxLength={VALIDATION.QUESTION_MAX_LENGTH}
            minLength={VALIDATION.QUESTION_MIN_LENGTH}
            examples={EXAMPLES.questions}
            error={errors.question}
          />
        </CardContent>
      </Card>

      {/* Error Message */}
      {error && (
        <div className="flex items-center gap-3 rounded-md border border-destructive/50 bg-destructive/10 p-4 text-destructive">
          <AlertCircle className="h-5 w-5 flex-shrink-0" />
          <span className="text-sm font-medium">{error}</span>
        </div>
      )}

      {/* Submit Button */}
      <div className="flex flex-col items-center gap-3 pt-2">
        <Button
          type="submit"
          size="lg"
          disabled={isLoading}
          className="min-w-[200px]"
        >
          {isLoading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>Running Simulation...</span>
            </>
          ) : (
            <>
              <Play className="h-4 w-4" />
              <span>Run Simulation</span>
            </>
          )}
        </Button>
        <p className="text-sm text-muted-foreground">
          Simulation typically takes 1-2 minutes
        </p>
      </div>
    </form>
  )
}
