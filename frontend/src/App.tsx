import { useState, useCallback } from 'react'
import { Sparkles, Github, ExternalLink, HelpCircle } from 'lucide-react'
import { SimulationForm } from './components/input/SimulationForm'
import { SimulationProgress } from './components/progress/SimulationProgress'
import { ResultsDashboard } from './components/results/ResultsDashboard'
import { OnboardingModal } from './components/onboarding/OnboardingModal'
import { MethodologyPage } from './components/methodology/MethodologyPage'
import { Button } from './components/common/Button'
import { useSimulation } from './api/hooks'
import { useToast } from './lib/toast-context'
import { ApiError } from './api/client'
import type { PresetScenario } from './lib/presets'
import type { SimulationRequest, SimulationResponse } from './api/types'

type AppState = 'form' | 'loading' | 'results'

export default function App() {
  const [appState, setAppState] = useState<AppState>('form')
  const [lastRequest, setLastRequest] = useState<SimulationRequest | null>(null)
  const [result, setResult] = useState<SimulationResponse | null>(null)
  const [initialPreset, setInitialPreset] = useState<PresetScenario | null>(null)
  const [showMethodology, setShowMethodology] = useState(false)

  const simulation = useSimulation()
  const { showToast } = useToast()

  const handlePresetFromOnboarding = useCallback((preset: PresetScenario) => {
    setInitialPreset(preset)
  }, [])

  const handleSubmit = useCallback(
    async (request: SimulationRequest) => {
      setLastRequest(request)
      setAppState('loading')

      try {
        const response = await simulation.mutateAsync(request)
        setResult(response)
        setAppState('results')
        showToast({
          type: 'success',
          title: 'Simulation complete',
          message: 'Results are ready to explore',
        })
      } catch (error) {
        setAppState('form')
        if (error instanceof ApiError) {
          showToast({
            type: 'error',
            title: 'Simulation failed',
            message: error.userMessage,
            action: error.retryable
              ? {
                  label: 'Retry',
                  onClick: () => handleSubmit(request),
                }
              : undefined,
          })
        } else {
          showToast({
            type: 'error',
            title: 'Simulation failed',
            message: 'An unexpected error occurred. Please try again.',
          })
        }
      }
    },
    [simulation, showToast]
  )

  const handleReset = useCallback(() => {
    setResult(null)
    setLastRequest(null)
    setAppState('form')
    simulation.reset()
  }, [simulation])

  const handleCancel = useCallback(() => {
    setAppState('form')
  }, [])

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto flex h-14 max-w-screen-2xl items-center px-4">
          <div className="mr-4 flex">
            <a className="mr-6 flex items-center space-x-2" href="/">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
                <Sparkles className="h-4 w-4 text-primary-foreground" />
              </div>
              <span className="font-semibold">Temporal Society</span>
            </a>
          </div>
          <div className="flex flex-1 items-center justify-end space-x-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowMethodology(true)}
            >
              <HelpCircle className="mr-2 h-4 w-4" />
              How It Works
            </Button>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
            >
              <Button variant="ghost" size="icon">
                <Github className="h-4 w-4" />
                <span className="sr-only">GitHub</span>
              </Button>
            </a>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto max-w-screen-xl px-4 py-10">
        {appState === 'form' && (
          <div className="space-y-12">
            {/* Hero Section */}
            <div className="mx-auto max-w-3xl text-center">
              <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
                How do events shape{' '}
                <span className="text-primary">collective sentiment</span>?
              </h1>
              <p className="mt-6 text-lg text-muted-foreground">
                Define two events and watch how a simulated population of
                diverse personalities reacts over time. The same second event
                produces different outcomes depending on when it occurs.
              </p>
            </div>

            {/* Form */}
            <div className="mx-auto max-w-2xl">
              <SimulationForm
                onSubmit={handleSubmit}
                isLoading={simulation.isPending}
                error={simulation.error?.message}
                initialPreset={initialPreset}
              />
            </div>

            {/* Feature Highlights */}
            <div className="mx-auto grid max-w-4xl grid-cols-1 gap-6 sm:grid-cols-3">
              <FeatureCard
                title="18 Personality Types"
                description="From Optimistic Engagers to Contrarian Challengers, each archetype responds uniquely"
              />
              <FeatureCard
                title="Temporal Dynamics"
                description="The gap between events matters. Recovery, memory decay, and stress shape responses"
              />
              <FeatureCard
                title="AI-Powered Insights"
                description="LLM interprets events for each personality and generates authentic interview responses"
              />
            </div>
          </div>
        )}

        {appState === 'results' && result && lastRequest && (
          <ResultsDashboard
            result={result}
            eventA={lastRequest.event_a}
            eventB={lastRequest.event_b}
            onReset={handleReset}
          />
        )}
      </main>

      {/* Loading Overlay */}
      <SimulationProgress isLoading={appState === 'loading'} onCancel={handleCancel} />

      {/* Onboarding Modal */}
      <OnboardingModal onSelectPreset={handlePresetFromOnboarding} />

      {/* Methodology Page */}
      <MethodologyPage
        isOpen={showMethodology}
        onClose={() => setShowMethodology(false)}
      />

      {/* Footer */}
      <footer className="border-t py-6 md:py-0">
        <div className="container mx-auto flex flex-col items-center justify-between gap-4 px-4 md:h-14 md:flex-row">
          <p className="text-sm text-muted-foreground">
            Built with continuous temporal dynamics simulation
          </p>
          <div className="flex items-center gap-4">
            <a
              href="https://openrouter.ai"
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-muted-foreground hover:text-foreground transition-colors inline-flex items-center gap-1"
            >
              Powered by OpenRouter
              <ExternalLink className="h-3 w-3" />
            </a>
          </div>
        </div>
      </footer>
    </div>
  )
}

interface FeatureCardProps {
  title: string
  description: string
}

function FeatureCard({ title, description }: FeatureCardProps) {
  return (
    <div className="rounded-lg border bg-card p-6 text-center">
      <h3 className="font-semibold">{title}</h3>
      <p className="mt-2 text-sm text-muted-foreground">{description}</p>
    </div>
  )
}
