# Frontend

React 18 frontend for the Temporal Society Simulator with a bold orange + white design, glassmorphism effects, and smooth micro-animations.

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Animations
- **Recharts** - Data visualization
- **React Query** - Server state management
- **Lucide React** - Icons

## Project Structure

```
src/
├── api/
│   ├── client.ts       # API client with error handling
│   ├── hooks.ts        # React Query hooks
│   └── types.ts        # TypeScript types
│
├── components/
│   ├── common/         # Shared UI components
│   │   ├── Button.tsx
│   │   ├── Card.tsx
│   │   ├── Badge.tsx
│   │   ├── Skeleton.tsx
│   │   ├── Toast.tsx
│   │   ├── ErrorBoundary.tsx
│   │   └── NetworkStatus.tsx
│   │
│   ├── input/          # Form components
│   │   ├── EventInput.tsx
│   │   ├── TimeSlider.tsx
│   │   ├── SimulationForm.tsx
│   │   └── PresetSelector.tsx
│   │
│   ├── results/        # Results display
│   │   ├── SentimentTimeline.tsx
│   │   ├── SentimentSummaryCard.tsx
│   │   ├── InterviewResponseCard.tsx
│   │   └── ResultsDashboard.tsx
│   │
│   ├── progress/       # Loading states
│   │   └── SimulationProgress.tsx
│   │
│   ├── onboarding/     # First-time user experience
│   │   └── OnboardingModal.tsx
│   │
│   └── methodology/    # Documentation
│       ├── MethodologyPage.tsx
│       └── ArchetypeExplorer.tsx
│
├── lib/
│   ├── constants.ts    # App constants
│   ├── utils.ts        # Helper functions
│   ├── archetypes.ts   # Archetype config
│   ├── presets.ts      # Scenario presets
│   └── toast-context.tsx # Toast state management
│
├── App.tsx             # Main app component
├── main.tsx            # Entry point
└── index.css           # Global styles
```

## Development

### Setup

```bash
npm install
```

### Development Server

```bash
npm run dev
```

Opens at http://localhost:5173 with hot module replacement.

### Type Checking

```bash
npx tsc --noEmit
```

### Build

```bash
npm run build
```

Output in `dist/` directory.

## Environment Variables

Create a `.env` file:

```
VITE_API_URL=http://localhost:8000
```

## Key Components

### SimulationForm

Main input form with:
- PresetSelector for quick-start scenarios
- EventInput for describing events
- TimeSlider for days between events
- Form validation with inline errors

### ResultsDashboard

Results display with:
- SentimentTimeline chart showing mood/stress over time
- SentimentSummaryCard for each event
- InterviewResponseCard for agent interviews

### Toast System

Global notification system:
```tsx
const { showToast } = useToast()

showToast({
  type: 'error',
  title: 'Failed',
  message: 'Something went wrong',
  action: { label: 'Retry', onClick: () => {} }
})
```

### Error Handling

- ErrorBoundary catches React render errors
- ApiError class categorizes API errors
- NetworkStatus shows offline banner
- Retry logic with exponential backoff

## Styling

### Color Palette

```css
/* Primary Orange */
primary-500: #F97316

/* Sentiment Colors */
very-negative: #EF4444
negative: #F97316
neutral: #A3A3A3
positive: #22C55E
very-positive: #10B981
```

### Glassmorphism

```css
.glass-card {
  @apply bg-white/80 backdrop-blur-md border border-white/20 rounded-2xl shadow-card;
}
```

## Animation Patterns

Using Framer Motion:

```tsx
// Card hover
<motion.div whileHover={{ scale: 1.02, y: -4 }}>

// Fade in up
<motion.div
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
>

// Stagger children
<motion.div
  variants={{ visible: { transition: { staggerChildren: 0.1 } } }}
>
```
