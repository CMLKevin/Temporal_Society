import { useState } from 'react'
import { motion } from 'framer-motion'
import { X, Brain, Users, Zap, Network, AlertTriangle } from 'lucide-react'
import { ArchetypeExplorer } from './ArchetypeExplorer'

interface MethodologyPageProps {
  isOpen: boolean
  onClose: () => void
}

type Section = 'overview' | 'agents' | 'archetypes' | 'network' | 'events' | 'limitations'

const SECTIONS = [
  { id: 'overview', label: 'Overview', icon: Brain },
  { id: 'agents', label: 'Agent Model', icon: Users },
  { id: 'archetypes', label: 'Archetypes', icon: Users },
  { id: 'network', label: 'Network', icon: Network },
  { id: 'events', label: 'Events', icon: Zap },
  { id: 'limitations', label: 'Limitations', icon: AlertTriangle },
] as const

export function MethodologyPage({ isOpen, onClose }: MethodologyPageProps) {
  const [activeSection, setActiveSection] = useState<Section>('overview')

  if (!isOpen) return null

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 bg-background overflow-auto"
    >
      {/* Header */}
      <header className="sticky top-0 bg-card/90 backdrop-blur-md border-b border-border z-10">
        <div className="max-w-4xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-xl font-bold text-foreground">How It Works</h1>
            <button
              onClick={onClose}
              className="p-2 text-muted-foreground hover:text-foreground transition-colors rounded-lg hover:bg-accent"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Section Navigation */}
          <nav className="flex gap-1 mt-4 overflow-x-auto pb-2">
            {SECTIONS.map((section) => {
              const Icon = section.icon
              const isActive = activeSection === section.id
              return (
                <button
                  key={section.id}
                  onClick={() => setActiveSection(section.id as Section)}
                  className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                    isActive
                      ? 'bg-primary/20 text-primary'
                      : 'text-muted-foreground hover:bg-accent'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {section.label}
                </button>
              )
            })}
          </nav>
        </div>
      </header>

      {/* Content */}
      <main className="max-w-4xl mx-auto px-6 py-8">
        {activeSection === 'overview' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="prose prose-invert max-w-none"
          >
            <h2 className="text-foreground">Overview</h2>
            <p className="lead text-muted-foreground">
              The Temporal Society Simulator models how a population of diverse individuals
              responds to sequential events over time. It combines behavioral economics
              principles with agent-based modeling to explore collective sentiment dynamics.
            </p>

            <h3 className="text-foreground">What This Simulator Does</h3>
            <ul className="text-muted-foreground">
              <li>Simulates 100 virtual individuals with distinct personality types</li>
              <li>Processes two events occurring at different times</li>
              <li>Tracks mood, stress, and reference point adaptation</li>
              <li>Models social influence through network connections</li>
              <li>Generates interview responses reflecting each individual's state</li>
            </ul>

            <h3 className="text-foreground">Key Concepts</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 not-prose">
              <div className="p-4 bg-blue-500/10 border border-blue-500/20 rounded-lg">
                <h4 className="font-semibold text-blue-400 mb-2">Hedonic Adaptation</h4>
                <p className="text-sm text-blue-400/80">
                  Over time, people's emotional responses return toward their baseline.
                  The simulation models this recovery process.
                </p>
              </div>
              <div className="p-4 bg-amber-500/10 border border-amber-500/20 rounded-lg">
                <h4 className="font-semibold text-amber-400 mb-2">Reference Points</h4>
                <p className="text-sm text-amber-400/80">
                  People evaluate new events relative to their expectations.
                  These reference points shift based on recent experiences.
                </p>
              </div>
              <div className="p-4 bg-purple-500/10 border border-purple-500/20 rounded-lg">
                <h4 className="font-semibold text-purple-400 mb-2">Social Contagion</h4>
                <p className="text-sm text-purple-400/80">
                  Emotions spread through social networks. Highly connected
                  individuals have more influence on collective mood.
                </p>
              </div>
              <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-lg">
                <h4 className="font-semibold text-red-400 mb-2">Stress Accumulation</h4>
                <p className="text-sm text-red-400/80">
                  Negative events increase stress, which affects how people
                  respond to subsequent events. Stress decays over time.
                </p>
              </div>
            </div>
          </motion.div>
        )}

        {activeSection === 'agents' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="prose prose-invert max-w-none [&_h2]:text-foreground [&_h3]:text-foreground [&_p]:text-muted-foreground [&_li]:text-muted-foreground [&_strong]:text-foreground"
          >
            <h2>The Agent Model</h2>
            <p>
              Each agent in the simulation maintains a continuous state vector that evolves
              through time. The state includes:
            </p>

            <h3>Mood Parameters</h3>
            <ul>
              <li><strong>Current Mood</strong> [-1, 1]: Emotional valence from very negative to very positive</li>
              <li><strong>Mood Baseline</strong>: The set point that mood reverts toward over time</li>
              <li><strong>Volatility</strong>: How much mood swings in response to events</li>
              <li><strong>Inertia</strong>: Resistance to mood change / slowness of mean reversion</li>
            </ul>

            <h3>Reference Point (Prospect Theory)</h3>
            <ul>
              <li><strong>Reference Point</strong>: Current expectation anchor for evaluating events</li>
              <li><strong>Gain Adaptation Rate</strong>: How fast expectations rise after positive events</li>
              <li><strong>Loss Adaptation Rate</strong>: How fast expectations fall after negative events (typically slower)</li>
            </ul>

            <h3>Stress / Allostatic Load</h3>
            <ul>
              <li><strong>Stress Level</strong> [0, 1]: Accumulated stress from negative experiences</li>
              <li><strong>Stress Sensitivity</strong>: Individual reactivity to stressful events</li>
              <li><strong>Stress Recovery</strong>: Daily stress decay rate</li>
            </ul>

            <h3>Network Position</h3>
            <ul>
              <li><strong>Susceptibility</strong>: How much this agent is influenced by neighbors</li>
              <li><strong>Influence</strong>: How much this agent influences neighbors</li>
              <li><strong>Network Position</strong>: Eigenvector centrality in the social network</li>
            </ul>
          </motion.div>
        )}

        {activeSection === 'archetypes' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <div className="prose prose-invert max-w-none mb-8 [&_h2]:text-foreground [&_p]:text-muted-foreground">
              <h2>The 18 Archetypes</h2>
              <p>
                Rather than generating unique personas via LLM (expensive and slow), we define
                18 behavioral archetypes. Individual agents are sampled from archetypes with
                ~15% variation to create realistic diversity while maintaining computational efficiency.
              </p>
            </div>
            <ArchetypeExplorer />
          </motion.div>
        )}

        {activeSection === 'network' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="prose prose-invert max-w-none [&_h2]:text-foreground [&_h3]:text-foreground [&_p]:text-muted-foreground [&_li]:text-muted-foreground [&_strong]:text-foreground"
          >
            <h2>Network Dynamics</h2>
            <p>
              Agents are connected in a social network that models how sentiment spreads
              through a community.
            </p>

            <h3>Network Structure</h3>
            <p>
              The simulation uses a <strong>Barabasi-Albert preferential attachment model</strong>,
              which produces scale-free networks similar to real social networks:
            </p>
            <ul>
              <li>A few "hub" nodes have many connections (high influence)</li>
              <li>Most nodes have relatively few connections</li>
              <li>This creates realistic information cascade dynamics</li>
            </ul>

            <h3>Influence Propagation</h3>
            <p>
              At each time step, agents are influenced by their network neighbors:
            </p>
            <pre className="bg-muted border border-border p-4 rounded-lg overflow-x-auto text-muted-foreground">
{`influence = susceptibility * sum(
  neighbor_influence * neighbor_mood * edge_weight
) / normalization_factor`}
            </pre>
            <ul>
              <li>High-susceptibility agents are more affected by their neighbors</li>
              <li>High-influence agents have more impact on others</li>
              <li>Central nodes (hubs) can shift collective mood significantly</li>
            </ul>
          </motion.div>
        )}

        {activeSection === 'events' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="prose prose-invert max-w-none [&_h2]:text-foreground [&_h3]:text-foreground [&_p]:text-muted-foreground [&_li]:text-muted-foreground [&_strong]:text-foreground"
          >
            <h2>Event Processing</h2>
            <p>
              When an event occurs, the simulation processes it through several stages:
            </p>

            <h3>1. LLM Interpretation</h3>
            <p>
              An AI model (via OpenRouter) interprets the event for each archetype,
              determining:
            </p>
            <ul>
              <li>Perceived impact direction (positive, negative, or neutral)</li>
              <li>Impact magnitude (how significant)</li>
              <li>Uncertainty level (how predictable the outcome seems)</li>
            </ul>

            <h3>2. Impact Calculation</h3>
            <p>
              The raw impact is modified by individual factors:
            </p>
            <ul>
              <li>Volatility amplifies or dampens the mood change</li>
              <li>Current stress level affects sensitivity to negative events</li>
              <li>Reference point determines whether an event feels like a gain or loss</li>
            </ul>

            <h3>3. Temporal Dynamics</h3>
            <p>
              Between events, the simulation runs day-by-day updates:
            </p>
            <ul>
              <li>Mood gradually returns toward baseline (hedonic adaptation)</li>
              <li>Stress decays over time (recovery)</li>
              <li>Reference points shift based on recent experiences</li>
              <li>Network influence propagates mood changes</li>
            </ul>

            <h3>4. Interview Generation</h3>
            <p>
              After each event, the LLM generates interview responses for selected agents,
              incorporating their archetype, current mood, stress level, and the event context.
            </p>
          </motion.div>
        )}

        {activeSection === 'limitations' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="prose prose-invert max-w-none [&_h2]:text-foreground [&_h3]:text-foreground [&_p]:text-muted-foreground [&_li]:text-muted-foreground [&_strong]:text-foreground"
          >
            <h2>Limitations</h2>
            <p>
              This simulation is a simplified model and should not be interpreted as
              predictive of real-world outcomes.
            </p>

            <h3>What This Doesn't Capture</h3>
            <ul>
              <li><strong>Individual Complexity</strong>: Real people have richer personalities than 18 archetypes</li>
              <li><strong>Information Asymmetry</strong>: Not everyone receives the same information at the same time</li>
              <li><strong>Behavioral Responses</strong>: People take actions that change their situations</li>
              <li><strong>External Factors</strong>: Economic conditions, weather, health, etc.</li>
              <li><strong>Cultural Context</strong>: Different communities interpret events differently</li>
              <li><strong>Media Effects</strong>: How information is framed matters</li>
            </ul>

            <h3>Model Assumptions</h3>
            <ul>
              <li>All agents receive events simultaneously</li>
              <li>Network structure is static during the simulation</li>
              <li>Parameter values are based on behavioral economics literature but not calibrated to specific populations</li>
              <li>LLM interpretations may not match how real people would perceive events</li>
            </ul>

            <div className="bg-amber-500/10 border border-amber-500/20 rounded-lg p-6 not-prose">
              <h4 className="font-semibold text-amber-400 mb-2 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5" />
                Use Responsibly
              </h4>
              <p className="text-amber-400/80">
                This tool is for educational and exploratory purposes. It demonstrates
                concepts from behavioral economics and agent-based modeling, but should
                not be used to make predictions about real communities or inform
                policy decisions.
              </p>
            </div>
          </motion.div>
        )}
      </main>
    </motion.div>
  )
}
