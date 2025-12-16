import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Check, Loader2, X, Brain, Cpu, MessageSquare, Sparkles } from 'lucide-react'
import { Button } from '../common/Button'
import { Card, CardContent } from '../common/Card'

interface SimulationProgressProps {
  isLoading: boolean
  onCancel?: () => void
}

interface ProgressStep {
  id: string
  label: string
  description: string
  icon: React.ElementType
  duration: number // estimated seconds
}

const STEPS: ProgressStep[] = [
  {
    id: 'interpret',
    label: 'Interpreting Events',
    description: 'AI analyzing how each personality type perceives the events',
    icon: Brain,
    duration: 30,
  },
  {
    id: 'simulate',
    label: 'Running Simulation',
    description: 'Computing temporal dynamics across the population',
    icon: Cpu,
    duration: 10,
  },
  {
    id: 'interview',
    label: 'Generating Interviews',
    description: 'Creating personalized responses from selected personas',
    icon: MessageSquare,
    duration: 40,
  },
  {
    id: 'summarize',
    label: 'Preparing Results',
    description: 'AI summarizing sentiment shifts and insights',
    icon: Sparkles,
    duration: 20,
  },
]

export function SimulationProgress({
  isLoading,
  onCancel,
}: SimulationProgressProps) {
  const [currentStepIndex, setCurrentStepIndex] = useState(0)
  const [elapsedTime, setElapsedTime] = useState(0)

  // Progress through steps based on elapsed time
  useEffect(() => {
    if (!isLoading) {
      setCurrentStepIndex(0)
      setElapsedTime(0)
      return
    }

    const interval = setInterval(() => {
      setElapsedTime((prev) => prev + 1)
    }, 1000)

    return () => clearInterval(interval)
  }, [isLoading])

  // Update current step based on elapsed time
  useEffect(() => {
    let accumulated = 0
    for (let i = 0; i < STEPS.length; i++) {
      accumulated += STEPS[i].duration
      if (elapsedTime < accumulated) {
        setCurrentStepIndex(i)
        break
      }
    }
  }, [elapsedTime])

  const totalDuration = STEPS.reduce((sum, step) => sum + step.duration, 0)
  const overallProgress = Math.min((elapsedTime / totalDuration) * 100, 95)

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  if (!isLoading) return null

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm"
      >
        <motion.div
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          exit={{ scale: 0.9, opacity: 0 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
        >
          <Card className="w-full max-w-lg">
            <CardContent className="p-8">
              {/* Header */}
              <div className="text-center mb-8">
                <motion.div
                  animate={{
                    boxShadow: [
                      '0 0 20px hsl(var(--primary) / 0.3)',
                      '0 0 40px hsl(var(--primary) / 0.5)',
                      '0 0 20px hsl(var(--primary) / 0.3)',
                    ],
                  }}
                  transition={{ duration: 2, repeat: Infinity }}
                  className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary/20 mb-4"
                >
                  <Loader2 className="w-8 h-8 text-primary animate-spin" />
                </motion.div>
                <h3 className="text-xl font-bold text-foreground">
                  Running Simulation
                </h3>
                <p className="text-sm text-muted-foreground mt-1">
                  This typically takes 1-2 minutes
                </p>
              </div>

              {/* Overall Progress Bar */}
              <div className="mb-8">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-muted-foreground">Overall Progress</span>
                  <span className="text-sm font-medium text-primary">
                    {formatTime(elapsedTime)}
                  </span>
                </div>
                <div className="h-2 bg-border rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-primary rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: `${overallProgress}%` }}
                    transition={{ duration: 0.5 }}
                  />
                </div>
              </div>

              {/* Steps */}
              <div className="space-y-4">
                {STEPS.map((step, index) => {
                  const isComplete = index < currentStepIndex
                  const isCurrent = index === currentStepIndex
                  const isPending = index > currentStepIndex
                  const Icon = step.icon

                  return (
                    <motion.div
                      key={step.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.1 }}
                      className={`flex items-start gap-4 p-3 rounded-lg transition-colors ${
                        isCurrent
                          ? 'bg-primary/10 border border-primary/20'
                          : 'bg-transparent'
                      }`}
                    >
                      {/* Step Icon */}
                      <div
                        className={`flex-shrink-0 w-10 h-10 rounded-lg flex items-center justify-center ${
                          isComplete
                            ? 'bg-emerald-500/20'
                            : isCurrent
                            ? 'bg-primary/20'
                            : 'bg-muted'
                        }`}
                      >
                        {isComplete ? (
                          <Check className="w-5 h-5 text-emerald-500" />
                        ) : isCurrent ? (
                          <motion.div
                            animate={{ rotate: 360 }}
                            transition={{
                              duration: 1,
                              repeat: Infinity,
                              ease: 'linear',
                            }}
                          >
                            <Icon className="w-5 h-5 text-primary" />
                          </motion.div>
                        ) : (
                          <Icon className="w-5 h-5 text-muted-foreground" />
                        )}
                      </div>

                      {/* Step Content */}
                      <div className="flex-1 min-w-0">
                        <p
                          className={`font-medium ${
                            isComplete
                              ? 'text-emerald-500'
                              : isCurrent
                              ? 'text-primary'
                              : 'text-muted-foreground'
                          }`}
                        >
                          {step.label}
                        </p>
                        <p
                          className={`text-sm ${
                            isPending ? 'text-muted-foreground/50' : 'text-muted-foreground'
                          }`}
                        >
                          {step.description}
                        </p>
                      </div>

                      {/* Status */}
                      {isCurrent && (
                        <motion.div
                          initial={{ opacity: 0 }}
                          animate={{ opacity: 1 }}
                          className="flex-shrink-0"
                        >
                          <span className="text-xs font-medium text-primary bg-primary/20 px-2 py-1 rounded-full">
                            In Progress
                          </span>
                        </motion.div>
                      )}
                    </motion.div>
                  )
                })}
              </div>

              {/* Cancel Button */}
              {onCancel && (
                <div className="mt-8 flex justify-center">
                  <Button variant="ghost" size="sm" onClick={onCancel}>
                    <X className="w-4 h-4" />
                    Cancel
                  </Button>
                </div>
              )}

              {/* Fun Facts / Tips */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 1 }}
                className="mt-8 pt-6 border-t border-border"
              >
                <p className="text-xs text-muted-foreground text-center">
                  28 AI calls are being made to simulate how different personality
                  types react to events over time.
                </p>
              </motion.div>
            </CardContent>
          </Card>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  )
}
