import {
  Sparkles,
  Eye,
  Briefcase,
  Megaphone,
  Search,
  Heart,
  Ghost,
  Flame,
  Scale,
  Clock,
  Compass,
  Shield,
  AlertCircle,
  Sun,
  Trophy,
  Brain,
  Users,
  Zap,
  type LucideIcon,
} from 'lucide-react'

export interface ArchetypeConfig {
  color: string
  bgColor: string
  textColor: string
  borderColor: string
  icon: LucideIcon
  description: string
}

export const ARCHETYPES: Record<string, ArchetypeConfig> = {
  // Original 8 Archetypes
  'Optimistic Engager': {
    color: '#10B981',
    bgColor: 'bg-emerald-100',
    textColor: 'text-emerald-700',
    borderColor: 'border-emerald-400',
    icon: Sparkles,
    description: 'Positive, active, quick to share good news',
  },
  'Anxious Observer': {
    color: '#8B5CF6',
    bgColor: 'bg-violet-100',
    textColor: 'text-violet-700',
    borderColor: 'border-violet-400',
    icon: Eye,
    description: 'Worried, attentive to threats, slow to recover',
  },
  'Steady Professional': {
    color: '#3B82F6',
    bgColor: 'bg-blue-100',
    textColor: 'text-blue-700',
    borderColor: 'border-blue-400',
    icon: Briefcase,
    description: 'Measured, low volatility, reference-dependent',
  },
  'Reactive Amplifier': {
    color: '#F97316',
    bgColor: 'bg-orange-100',
    textColor: 'text-orange-700',
    borderColor: 'border-orange-400',
    icon: Megaphone,
    description: 'High influence, high volatility, spreads sentiment',
  },
  'Skeptical Analyst': {
    color: '#6B7280',
    bgColor: 'bg-gray-100',
    textColor: 'text-gray-700',
    borderColor: 'border-gray-400',
    icon: Search,
    description: 'Questions everything, slow to shift, low susceptibility',
  },
  'Empathetic Connector': {
    color: '#EC4899',
    bgColor: 'bg-pink-100',
    textColor: 'text-pink-700',
    borderColor: 'border-pink-400',
    icon: Heart,
    description: 'High susceptibility, absorbs network mood',
  },
  'Disengaged Lurker': {
    color: '#94A3B8',
    bgColor: 'bg-slate-100',
    textColor: 'text-slate-700',
    borderColor: 'border-slate-400',
    icon: Ghost,
    description: 'Low influence, low susceptibility, minimal reaction',
  },
  'Passionate Advocate': {
    color: '#EF4444',
    bgColor: 'bg-red-100',
    textColor: 'text-red-700',
    borderColor: 'border-red-400',
    icon: Flame,
    description: 'Strong opinions, high influence, polarizing',
  },
  // 10 Additional Archetypes
  'Pragmatic Realist': {
    color: '#0891B2',
    bgColor: 'bg-cyan-100',
    textColor: 'text-cyan-700',
    borderColor: 'border-cyan-400',
    icon: Scale,
    description: 'Fact-focused, practical, assesses situations objectively',
  },
  'Nostalgic Traditionalist': {
    color: '#D97706',
    bgColor: 'bg-amber-100',
    textColor: 'text-amber-700',
    borderColor: 'border-amber-400',
    icon: Clock,
    description: 'Values stability, compares to past, resistant to change',
  },
  'Curious Explorer': {
    color: '#4F46E5',
    bgColor: 'bg-indigo-100',
    textColor: 'text-indigo-700',
    borderColor: 'border-indigo-400',
    icon: Compass,
    description: 'Open-minded, adaptable, seeks diverse perspectives',
  },
  'Protective Guardian': {
    color: '#0284C7',
    bgColor: 'bg-sky-100',
    textColor: 'text-sky-700',
    borderColor: 'border-sky-400',
    icon: Shield,
    description: 'Family-focused, community-minded, alert to risks',
  },
  'Cynical Veteran': {
    color: '#78716C',
    bgColor: 'bg-stone-100',
    textColor: 'text-stone-700',
    borderColor: 'border-stone-400',
    icon: AlertCircle,
    description: 'Seen it all, low trust in institutions, expects disappointment',
  },
  'Hopeful Idealist': {
    color: '#EAB308',
    bgColor: 'bg-yellow-100',
    textColor: 'text-yellow-700',
    borderColor: 'border-yellow-400',
    icon: Sun,
    description: 'Believes in positive outcomes, resilient optimism, trusting',
  },
  'Competitive Achiever': {
    color: '#65A30D',
    bgColor: 'bg-lime-100',
    textColor: 'text-lime-700',
    borderColor: 'border-lime-400',
    icon: Trophy,
    description: 'Success-driven, views events as opportunities or threats',
  },
  'Quiet Contemplator': {
    color: '#52525B',
    bgColor: 'bg-zinc-100',
    textColor: 'text-zinc-700',
    borderColor: 'border-zinc-400',
    icon: Brain,
    description: 'Deep thinker, slow to react, forms lasting opinions',
  },
  'Social Harmonizer': {
    color: '#E11D48',
    bgColor: 'bg-rose-100',
    textColor: 'text-rose-700',
    borderColor: 'border-rose-400',
    icon: Users,
    description: 'Seeks consensus, uncomfortable with conflict, peacemaker',
  },
  'Contrarian Challenger': {
    color: '#9333EA',
    bgColor: 'bg-purple-100',
    textColor: 'text-purple-700',
    borderColor: 'border-purple-400',
    icon: Zap,
    description: 'Questions mainstream, independent thinker, provocative',
  },
}

export function getArchetypeConfig(archetype: string): ArchetypeConfig {
  return ARCHETYPES[archetype] || ARCHETYPES['Skeptical Analyst']
}
