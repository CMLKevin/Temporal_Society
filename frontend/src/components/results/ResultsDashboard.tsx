import { useState, useMemo } from 'react'
import { Clock, Cpu, DollarSign, RotateCcw } from 'lucide-react'
import { SentimentTimeline } from './SentimentTimeline'
import { SentimentSummaryCard } from './SentimentSummaryCard'
import { InterviewResponseCard } from './InterviewResponseCard'
import { NetworkVisualization } from './NetworkVisualization'
import { AgentDetailPanel } from './AgentDetailPanel'
import { NetworkLegend } from './NetworkLegend'
import { TimePointSelector } from './TimePointSelector'
import { Button } from '../common/Button'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../common/Card'
import { cn } from '../../lib/utils'
import type { SimulationResponse, AgentState } from '../../api/types'

interface ResultsDashboardProps {
  result: SimulationResponse
  eventA: string
  eventB: string
  onReset: () => void
}

type InterviewTab = 'after_a' | 'after_b'
type NetworkTimePoint = 'after_a' | 'after_b'

export function ResultsDashboard({
  result,
  eventA,
  eventB,
  onReset,
}: ResultsDashboardProps) {
  const [interviewTab, setInterviewTab] = useState<InterviewTab>('after_a')
  const [networkTimepoint, setNetworkTimepoint] = useState<NetworkTimePoint>('after_b')
  const [selectedAgent, setSelectedAgent] = useState<AgentState | null>(null)

  const activeInterviews =
    interviewTab === 'after_a'
      ? result.interviews.after_a
      : result.interviews.after_b

  const selectedAgentNeighbors = useMemo(() => {
    if (!result.network || !selectedAgent) return []
    const neighborIds = result.network.edges
      .filter(e => e.source === selectedAgent.id || e.target === selectedAgent.id)
      .map(e => e.source === selectedAgent.id ? e.target : e.source)
    const agents = networkTimepoint === 'after_a'
      ? result.network.agents_after_a
      : result.network.agents_after_b
    return agents.filter(a => neighborIds.includes(a.id))
  }, [result.network, selectedAgent, networkTimepoint])

  return (
    <div className="space-y-8">
      {/* Header with Meta Info */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">
            Simulation Results
          </h2>
          <p className="text-sm text-muted-foreground">
            ID: {result.simulation_id.slice(0, 8)}...
          </p>
        </div>

        <Button variant="outline" onClick={onReset}>
          <RotateCcw className="mr-2 h-4 w-4" />
          New Simulation
        </Button>
      </div>

      {/* Meta Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <MetaStat
          icon={Clock}
          label="Simulation Time"
          value={`${(result.meta.simulation_time_ms / 1000).toFixed(1)}s`}
        />
        <MetaStat
          icon={Cpu}
          label="AI Calls"
          value={result.meta.total_llm_calls.toString()}
        />
        <MetaStat
          icon={DollarSign}
          label="Estimated Cost"
          value={`$${result.meta.estimated_cost.toFixed(4)}`}
        />
      </div>

      {/* Timeline */}
      <SentimentTimeline data={result.timeline} />

      {/* Network Visualization */}
      {result.network && (
        <Card>
          <CardHeader>
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <div>
                <CardTitle>Population Network</CardTitle>
                <CardDescription>
                  {result.network.agents_after_a.length} individuals and their connections
                </CardDescription>
              </div>
              <TimePointSelector
                value={networkTimepoint}
                onChange={setNetworkTimepoint}
              />
            </div>
          </CardHeader>
          <CardContent>
            <div className="relative h-[500px] rounded-lg bg-muted/50 overflow-hidden">
              <NetworkVisualization
                network={result.network}
                timepoint={networkTimepoint}
                onAgentSelect={setSelectedAgent}
                selectedAgentId={selectedAgent?.id ?? null}
              />
            </div>
            <NetworkLegend className="mt-4" />
          </CardContent>
        </Card>
      )}

      {/* Agent Detail Panel */}
      {selectedAgent && (
        <AgentDetailPanel
          agent={selectedAgent}
          neighbors={selectedAgentNeighbors}
          onClose={() => setSelectedAgent(null)}
        />
      )}

      {/* Sentiment Summaries */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <SentimentSummaryCard
          title="After Event A"
          eventLabel={truncateText(eventA, 60)}
          result={result.sentiment_after_a}
        />
        <SentimentSummaryCard
          title="After Event B"
          eventLabel={truncateText(eventB, 60)}
          result={result.sentiment_after_b}
        />
      </div>

      {/* Interviews Section */}
      <Card>
        <CardHeader>
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <CardTitle>Population Interviews</CardTitle>
              <CardDescription>
                Responses from selected personas
              </CardDescription>
            </div>

            {/* Tab Buttons */}
            <div className="inline-flex h-9 items-center justify-center rounded-lg bg-muted p-1 text-muted-foreground">
              <TabButton
                active={interviewTab === 'after_a'}
                onClick={() => setInterviewTab('after_a')}
              >
                After Event A
              </TabButton>
              <TabButton
                active={interviewTab === 'after_b'}
                onClick={() => setInterviewTab('after_b')}
              >
                After Event B
              </TabButton>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          {activeInterviews.map((interview, i) => (
            <InterviewResponseCard
              key={`${interviewTab}-${interview.persona_id}`}
              interview={interview}
              index={i}
            />
          ))}
        </CardContent>
      </Card>
    </div>
  )
}

interface MetaStatProps {
  icon: React.ElementType
  label: string
  value: string
}

function MetaStat({ icon: Icon, label, value }: MetaStatProps) {
  return (
    <Card>
      <CardContent className="flex items-center gap-4 p-4">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
          <Icon className="h-5 w-5 text-primary" />
        </div>
        <div>
          <p className="text-xs text-muted-foreground">{label}</p>
          <p className="text-lg font-semibold tabular-nums">{value}</p>
        </div>
      </CardContent>
    </Card>
  )
}

interface TabButtonProps {
  active: boolean
  onClick: () => void
  children: React.ReactNode
}

function TabButton({ active, onClick, children }: TabButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        'inline-flex items-center justify-center whitespace-nowrap rounded-md px-3 py-1 text-sm font-medium ring-offset-background transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50',
        active
          ? 'bg-background text-foreground shadow'
          : 'hover:bg-background/50 hover:text-foreground'
      )}
    >
      {children}
    </button>
  )
}

function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength - 3) + '...'
}
