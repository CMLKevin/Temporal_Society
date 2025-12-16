import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatMood(mood: number): string {
  if (mood >= 0.6) return 'Very Positive'
  if (mood >= 0.2) return 'Positive'
  if (mood >= -0.2) return 'Neutral'
  if (mood >= -0.6) return 'Negative'
  return 'Very Negative'
}

export function formatStress(stress: number): 'low' | 'medium' | 'high' {
  if (stress < 0.3) return 'low'
  if (stress < 0.7) return 'medium'
  return 'high'
}

export function formatPercentage(value: number): string {
  return `${(value * 100).toFixed(1)}%`
}

export function formatCost(cost: number): string {
  return `$${cost.toFixed(4)}`
}

export function formatDuration(ms: number): string {
  const seconds = Math.round(ms / 1000)
  if (seconds < 60) return `${seconds}s`
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = seconds % 60
  return `${minutes}m ${remainingSeconds}s`
}

export function getMoodColor(mood: number): string {
  if (mood >= 0.6) return '#10B981'
  if (mood >= 0.2) return '#22C55E'
  if (mood >= -0.2) return '#A3A3A3'
  if (mood >= -0.6) return '#F97316'
  return '#EF4444'
}

export function getStressColor(stress: number): string {
  if (stress < 0.3) return '#22C55E'
  if (stress < 0.7) return '#EAB308'
  return '#EF4444'
}
