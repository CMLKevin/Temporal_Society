import { cn } from '../../lib/utils'

interface SkeletonProps {
  className?: string
}

export function Skeleton({ className }: SkeletonProps) {
  return (
    <div
      className={cn(
        'bg-dark-surface-alt rounded-lg animate-shimmer',
        className
      )}
    />
  )
}

export function CardSkeleton() {
  return (
    <div className="bg-dark-surface border border-dark-border rounded-2xl p-6 space-y-4">
      <Skeleton className="h-6 w-1/3" />
      <Skeleton className="h-4 w-full" />
      <Skeleton className="h-4 w-4/5" />
      <Skeleton className="h-4 w-2/3" />
    </div>
  )
}

export function TimelineSkeleton() {
  return (
    <div className="bg-dark-surface border border-dark-border rounded-2xl p-6">
      <Skeleton className="h-6 w-48 mb-4" />
      <Skeleton className="h-64 w-full rounded-xl" />
    </div>
  )
}

export function InterviewSkeleton() {
  return (
    <div className="bg-dark-surface border border-dark-border rounded-2xl p-6 space-y-3">
      <div className="flex items-center gap-3">
        <Skeleton className="h-8 w-32 rounded-full" />
        <Skeleton className="h-4 w-24" />
      </div>
      <Skeleton className="h-4 w-full" />
      <Skeleton className="h-4 w-4/5" />
      <Skeleton className="h-4 w-3/4" />
    </div>
  )
}
