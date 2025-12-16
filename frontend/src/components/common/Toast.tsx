import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { X, CheckCircle, AlertCircle, AlertTriangle, Info } from 'lucide-react'
import { useToast, type Toast as ToastType } from '../../lib/toast-context'
import { cn } from '../../lib/utils'

const icons = {
  success: CheckCircle,
  error: AlertCircle,
  warning: AlertTriangle,
  info: Info,
}

// Dark theme toast styles
const styles = {
  success: {
    bg: 'bg-emerald-950/90',
    border: 'border-emerald-800',
    icon: 'text-emerald-400',
    title: 'text-emerald-200',
    message: 'text-emerald-300',
    progress: 'bg-emerald-500',
  },
  error: {
    bg: 'bg-red-950/90',
    border: 'border-red-800',
    icon: 'text-red-400',
    title: 'text-red-200',
    message: 'text-red-300',
    progress: 'bg-red-500',
  },
  warning: {
    bg: 'bg-amber-950/90',
    border: 'border-amber-800',
    icon: 'text-amber-400',
    title: 'text-amber-200',
    message: 'text-amber-300',
    progress: 'bg-amber-500',
  },
  info: {
    bg: 'bg-blue-950/90',
    border: 'border-blue-800',
    icon: 'text-blue-400',
    title: 'text-blue-200',
    message: 'text-blue-300',
    progress: 'bg-blue-500',
  },
}

interface ToastItemProps {
  toast: ToastType
  onRemove: (id: string) => void
}

function ToastItem({ toast, onRemove }: ToastItemProps) {
  const [progress, setProgress] = useState(100)
  const Icon = icons[toast.type]
  const style = styles[toast.type]
  const duration = toast.duration || 3000

  useEffect(() => {
    if (duration === 0) return

    const startTime = Date.now()
    const interval = setInterval(() => {
      const elapsed = Date.now() - startTime
      const remaining = Math.max(0, 100 - (elapsed / duration) * 100)
      setProgress(remaining)

      if (remaining === 0) {
        clearInterval(interval)
        onRemove(toast.id)
      }
    }, 50)

    return () => clearInterval(interval)
  }, [duration, toast.id, onRemove])

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: 100, scale: 0.9 }}
      animate={{ opacity: 1, x: 0, scale: 1 }}
      exit={{ opacity: 0, x: 100, scale: 0.9 }}
      transition={{ type: 'spring', stiffness: 400, damping: 30 }}
      className={cn(
        'relative w-80 rounded-xl border shadow-lg overflow-hidden backdrop-blur-sm',
        style.bg,
        style.border
      )}
      role="alert"
      aria-live="polite"
    >
      <div className="p-4">
        <div className="flex items-start gap-3">
          <Icon className={cn('w-5 h-5 flex-shrink-0 mt-0.5', style.icon)} />
          <div className="flex-1 min-w-0">
            <p className={cn('font-medium text-sm', style.title)}>
              {toast.title}
            </p>
            {toast.message && (
              <p className={cn('text-sm mt-1', style.message)}>
                {toast.message}
              </p>
            )}
            {toast.action && (
              <button
                onClick={() => {
                  toast.action?.onClick()
                  onRemove(toast.id)
                }}
                className={cn(
                  'mt-2 text-sm font-medium underline-offset-2 hover:underline',
                  style.title
                )}
              >
                {toast.action.label}
              </button>
            )}
          </div>
          <button
            onClick={() => onRemove(toast.id)}
            className={cn(
              'flex-shrink-0 p-1 rounded-lg hover:bg-white/10 transition-colors',
              style.icon
            )}
            aria-label="Dismiss"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Progress bar */}
      {duration > 0 && (
        <div className="h-1 bg-white/10">
          <motion.div
            className={cn('h-full', style.progress)}
            initial={{ width: '100%' }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.05, ease: 'linear' }}
          />
        </div>
      )}
    </motion.div>
  )
}

export function ToastContainer() {
  const { toasts, removeToast } = useToast()
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) return null

  return createPortal(
    <div
      className="fixed bottom-4 right-4 z-50 flex flex-col gap-2"
      aria-label="Notifications"
    >
      <AnimatePresence mode="popLayout">
        {toasts.map((toast) => (
          <ToastItem key={toast.id} toast={toast} onRemove={removeToast} />
        ))}
      </AnimatePresence>
    </div>,
    document.body
  )
}
