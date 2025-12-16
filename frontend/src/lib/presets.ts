import {
  Briefcase,
  Smartphone,
  Home,
  Thermometer,
  HeartPulse,
  GraduationCap,
  type LucideIcon,
} from 'lucide-react'

export interface PresetScenario {
  id: string
  name: string
  description: string
  icon: LucideIcon
  category: 'economic' | 'technology' | 'social' | 'political' | 'environmental'
  eventA: string
  eventB: string
  daysBetween: number
  interviewQuestion: string
}

export const PRESET_SCENARIOS: PresetScenario[] = [
  {
    id: 'economic-crisis',
    name: 'Economic Crisis',
    description: 'Layoffs followed by stimulus',
    icon: Briefcase,
    category: 'economic',
    eventA:
      'A major employer in the region announces 10,000 layoffs affecting workers across the local tech sector, with ripple effects expected throughout the community.',
    eventB:
      'The government announces a $500 million economic stimulus package specifically targeted at workers affected by recent layoffs, including job training and direct financial assistance.',
    daysBetween: 14,
    interviewQuestion: 'How has your outlook on job security and economic stability changed?',
  },
  {
    id: 'tech-scandal',
    name: 'Tech Scandal',
    description: 'Data breach and privacy shift',
    icon: Smartphone,
    category: 'technology',
    eventA:
      'A popular social media platform with millions of users is exposed for secretly selling personal user data to foreign governments without consent.',
    eventB:
      'A new privacy-focused social platform launches and gains 10 million users in its first week, with many migrating from the compromised platform.',
    daysBetween: 7,
    interviewQuestion: 'How do you feel about your digital privacy and online safety now?',
  },
  {
    id: 'housing-market',
    name: 'Housing Market',
    description: 'Price surge and rent control',
    icon: Home,
    category: 'social',
    eventA:
      'A comprehensive study reveals that average home prices in the region have increased by 40% over the past two years, with wages not keeping pace.',
    eventB:
      'The city council passes comprehensive rent control legislation affecting all residential neighborhoods, limiting annual rent increases to 3%.',
    daysBetween: 21,
    interviewQuestion: 'What are your housing plans and concerns for the next five years?',
  },
  {
    id: 'climate-response',
    name: 'Climate Response',
    description: 'Heat wave and green investment',
    icon: Thermometer,
    category: 'environmental',
    eventA:
      'A record-breaking heat wave lasting two weeks causes widespread power outages, water shortages, and multiple health emergencies across the region.',
    eventB:
      'A consortium of companies and government agencies announces a $2 billion investment in renewable energy infrastructure and grid modernization.',
    daysBetween: 10,
    interviewQuestion: 'How concerned are you about climate impacts on your daily life?',
  },
  {
    id: 'healthcare-policy',
    name: 'Healthcare Policy',
    description: 'Premium hikes and drug pricing',
    icon: HeartPulse,
    category: 'political',
    eventA:
      'Major insurance companies announce 25% premium increases for the following year, citing rising healthcare costs and inflation.',
    eventB:
      'New legislation is passed requiring generic drug availability for common medications, expected to lower prescription costs by 30% on average.',
    daysBetween: 14,
    interviewQuestion: 'How do you feel about accessing healthcare for yourself and your family?',
  },
  {
    id: 'education-shift',
    name: 'Education Shift',
    description: 'Hybrid learning adoption',
    icon: GraduationCap,
    category: 'social',
    eventA:
      'Local schools announce a permanent shift to a hybrid learning model combining in-person and remote instruction for all grade levels.',
    eventB:
      'A comprehensive longitudinal study is published showing students in hybrid learning environments perform equally well as traditional students on standardized assessments.',
    daysBetween: 30,
    interviewQuestion: 'How has your view of education and learning evolved recently?',
  },
]

export function getPresetById(id: string): PresetScenario | undefined {
  return PRESET_SCENARIOS.find((preset) => preset.id === id)
}

export const CATEGORY_COLORS = {
  economic: 'text-amber-600 bg-amber-50 border-amber-200',
  technology: 'text-blue-600 bg-blue-50 border-blue-200',
  social: 'text-purple-600 bg-purple-50 border-purple-200',
  political: 'text-red-600 bg-red-50 border-red-200',
  environmental: 'text-emerald-600 bg-emerald-50 border-emerald-200',
} as const
