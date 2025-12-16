import { type HTMLAttributes } from 'react'
import { cn } from '../../lib/utils'
import { getArchetypeConfig } from '../../lib/archetypes'

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  archetype: string
  showIcon?: boolean
  size?: 'sm' | 'md'
}

export function Badge({ archetype, showIcon = true, size = 'md', className, ...props }: BadgeProps) {
  const config = getArchetypeConfig(archetype)
  const Icon = config.icon

  const sizes = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-3 py-1 text-sm',
  }

  const iconSizes = {
    sm: 'w-3 h-3',
    md: 'w-4 h-4',
  }

  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 font-medium rounded-full',
        config.bgColor,
        config.textColor,
        sizes[size],
        className
      )}
      {...props}
    >
      {showIcon && <Icon className={iconSizes[size]} />}
      {archetype}
    </span>
  )
}
