import { useState, useEffect } from 'react'
import { createPortal } from 'react-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { X, Sparkles, ArrowRight, Users, Clock, Zap } from 'lucide-react'
import { Button } from '../common/Button'
import { PRESET_SCENARIOS, type PresetScenario } from '../../lib/presets'

const STORAGE_KEY = 'hasSeenOnboarding'

interface OnboardingModalProps {
  onComplete?: () => void
  onSelectPreset?: (preset: PresetScenario) => void
}

const FEATURED_PRESETS = PRESET_SCENARIOS.slice(0, 3)

export function OnboardingModal({ onComplete, onSelectPreset }: OnboardingModalProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [step, setStep] = useState(0)
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
    // Check if user has seen onboarding
    const hasSeen = localStorage.getItem(STORAGE_KEY)
    if (!hasSeen) {
      setIsOpen(true)
    }
  }, [])

  const handleClose = () => {
    localStorage.setItem(STORAGE_KEY, 'true')
    setIsOpen(false)
    onComplete?.()
  }

  const handleSkip = () => {
    handleClose()
  }

  const handleNext = () => {
    if (step < 2) {
      setStep(step + 1)
    } else {
      handleClose()
    }
  }

  const handlePresetClick = (preset: PresetScenario) => {
    handleClose()
    onSelectPreset?.(preset)
  }

  if (!mounted) return null

  return createPortal(
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
        >
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={handleSkip}
            className="absolute inset-0 bg-black/40 backdrop-blur-sm"
          />

          {/* Modal */}
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            transition={{ type: 'spring', stiffness: 400, damping: 30 }}
            className="relative w-full max-w-lg bg-card rounded-xl shadow-lg overflow-hidden border border-border"
          >
            {/* Close button */}
            <button
              onClick={handleSkip}
              className="absolute top-4 right-4 p-2 text-muted-foreground hover:text-foreground transition-colors z-10 rounded-lg hover:bg-accent"
              aria-label="Close"
            >
              <X className="w-5 h-5" />
            </button>

            {/* Content */}
            <div className="p-8">
              <AnimatePresence mode="wait">
                {step === 0 && (
                  <motion.div
                    key="step-0"
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="text-center"
                  >
                    <div className="w-16 h-16 mx-auto mb-6 rounded-2xl bg-primary/20 flex items-center justify-center">
                      <Sparkles className="w-8 h-8 text-primary" />
                    </div>
                    <h2 className="text-2xl font-bold text-foreground mb-3">
                      Welcome to Temporal Society
                    </h2>
                    <p className="text-muted-foreground mb-6">
                      Simulate how a community of diverse personalities responds to
                      events over time. Explore the psychology of collective
                      sentiment.
                    </p>
                  </motion.div>
                )}

                {step === 1 && (
                  <motion.div
                    key="step-1"
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="text-center"
                  >
                    <h2 className="text-2xl font-bold text-foreground mb-6">
                      How It Works
                    </h2>
                    <div className="space-y-4 text-left">
                      <div className="flex items-start gap-4">
                        <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center flex-shrink-0">
                          <Zap className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                          <h3 className="font-semibold text-foreground">
                            Define Two Events
                          </h3>
                          <p className="text-sm text-muted-foreground">
                            Describe an initial event and a follow-up that occurs
                            days later.
                          </p>
                        </div>
                      </div>
                      <div className="flex items-start gap-4">
                        <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center flex-shrink-0">
                          <Clock className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                          <h3 className="font-semibold text-foreground">
                            Time Matters
                          </h3>
                          <p className="text-sm text-muted-foreground">
                            The gap between events changes how people react. Watch
                            recovery and adaptation unfold.
                          </p>
                        </div>
                      </div>
                      <div className="flex items-start gap-4">
                        <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center flex-shrink-0">
                          <Users className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                          <h3 className="font-semibold text-foreground">
                            Diverse Reactions
                          </h3>
                          <p className="text-sm text-muted-foreground">
                            18 personality types respond differently. Read their
                            interview responses.
                          </p>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}

                {step === 2 && (
                  <motion.div
                    key="step-2"
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="text-center"
                  >
                    <h2 className="text-2xl font-bold text-foreground mb-3">
                      Get Started
                    </h2>
                    <p className="text-muted-foreground mb-6">
                      Choose a scenario to explore, or write your own.
                    </p>
                    <div className="space-y-3">
                      {FEATURED_PRESETS.map((preset) => {
                        const Icon = preset.icon
                        return (
                          <button
                            key={preset.id}
                            onClick={() => handlePresetClick(preset)}
                            className="w-full flex items-center gap-3 p-3 rounded-lg border-2 border-border hover:border-primary hover:bg-primary/5 transition-all text-left"
                          >
                            <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center flex-shrink-0">
                              <Icon className="w-5 h-5 text-primary" />
                            </div>
                            <div>
                              <h3 className="font-semibold text-foreground text-sm">
                                {preset.name}
                              </h3>
                              <p className="text-xs text-muted-foreground">
                                {preset.description}
                              </p>
                            </div>
                          </button>
                        )
                      })}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            {/* Footer */}
            <div className="px-8 pb-8">
              <div className="flex items-center justify-between">
                {/* Progress dots */}
                <div className="flex gap-2">
                  {[0, 1, 2].map((i) => (
                    <button
                      key={i}
                      onClick={() => setStep(i)}
                      className={`h-2 rounded-full transition-all ${
                        i === step
                          ? 'bg-primary w-6'
                          : 'bg-border hover:bg-muted-foreground w-2'
                      }`}
                      aria-label={`Go to step ${i + 1}`}
                    />
                  ))}
                </div>

                {/* Actions */}
                <div className="flex gap-3">
                  <Button variant="ghost" onClick={handleSkip}>
                    Skip
                  </Button>
                  {step < 2 ? (
                    <Button onClick={handleNext} className="gap-2">
                      Next
                      <ArrowRight className="w-4 h-4" />
                    </Button>
                  ) : (
                    <Button onClick={handleClose}>Start Exploring</Button>
                  )}
                </div>
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>,
    document.body
  )
}

// Hook to reset onboarding (useful for testing)
export function useResetOnboarding() {
  return () => {
    localStorage.removeItem(STORAGE_KEY)
    window.location.reload()
  }
}
