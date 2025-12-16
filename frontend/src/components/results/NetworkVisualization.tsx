import { useRef, useCallback, useState, useEffect, useMemo } from 'react'
import ForceGraph2D, { type ForceGraphMethods, type NodeObject, type LinkObject } from 'react-force-graph-2d'
import { getArchetypeConfig } from '../../lib/archetypes'
import type { NetworkData, AgentState } from '../../api/types'

interface GraphNode extends NodeObject {
  id: number
  archetype: string
  mood: number
  stress: number
  influence: number
  network_position: number
  isHub: boolean
}

interface GraphLink extends LinkObject {
  source: number | GraphNode
  target: number | GraphNode
  index?: number
}

interface NetworkVisualizationProps {
  network: NetworkData
  timepoint: 'after_a' | 'after_b'
  onAgentSelect: (agent: AgentState | null) => void
  selectedAgentId: number | null
  showPulses?: boolean
}

// Get mood color: green for positive, red for negative
function getMoodColor(mood: number): string {
  if (mood >= 0) {
    // Green spectrum: more positive = more saturated green
    const intensity = Math.min(1, mood)
    return `rgba(34, 197, 94, ${0.3 + intensity * 0.7})`
  } else {
    // Red spectrum: more negative = more saturated red
    const intensity = Math.min(1, Math.abs(mood))
    return `rgba(239, 68, 68, ${0.3 + intensity * 0.7})`
  }
}

export function NetworkVisualization({
  network,
  timepoint,
  onAgentSelect,
  selectedAgentId,
  showPulses = true,
}: NetworkVisualizationProps) {
  const graphRef = useRef<ForceGraphMethods<GraphNode, GraphLink>>()
  const containerRef = useRef<HTMLDivElement>(null)
  const [dimensions, setDimensions] = useState({ width: 800, height: 500 })
  const [hoveredNode, setHoveredNode] = useState<number | null>(null)

  // Get agents for current timepoint
  const agents = useMemo(() => {
    return timepoint === 'after_a' ? network.agents_after_a : network.agents_after_b
  }, [network, timepoint])

  // Build graph data
  const graphData = useMemo(() => {
    const nodes: GraphNode[] = agents.map(agent => ({
      id: agent.id,
      archetype: agent.archetype,
      mood: agent.mood,
      stress: agent.stress,
      influence: agent.influence,
      network_position: agent.network_position,
      isHub: network.hub_agents.includes(agent.id),
    }))

    const links: GraphLink[] = network.edges.map((edge, index) => ({
      source: edge.source,
      target: edge.target,
      index,
    }))

    return { nodes, links }
  }, [agents, network.edges, network.hub_agents])

  // Get connected node IDs for highlighting
  const connectedNodeIds = useMemo(() => {
    if (selectedAgentId === null) return new Set<number>()
    const connected = new Set<number>()
    connected.add(selectedAgentId)
    network.edges.forEach(edge => {
      if (edge.source === selectedAgentId) connected.add(edge.target)
      if (edge.target === selectedAgentId) connected.add(edge.source)
    })
    return connected
  }, [selectedAgentId, network.edges])

  // Handle container resize
  useEffect(() => {
    const updateDimensions = () => {
      if (containerRef.current) {
        setDimensions({
          width: containerRef.current.clientWidth,
          height: containerRef.current.clientHeight,
        })
      }
    }

    updateDimensions()
    const resizeObserver = new ResizeObserver(updateDimensions)
    if (containerRef.current) {
      resizeObserver.observe(containerRef.current)
    }

    return () => resizeObserver.disconnect()
  }, [])

  // Node click handler
  const handleNodeClick = useCallback((node: GraphNode) => {
    const agent = agents.find(a => a.id === node.id)
    onAgentSelect(agent || null)
  }, [agents, onAgentSelect])

  // Node hover handlers
  const handleNodeHover = useCallback((node: GraphNode | null) => {
    setHoveredNode(node?.id ?? null)
    if (containerRef.current) {
      containerRef.current.style.cursor = node ? 'pointer' : 'default'
    }
  }, [])

  // Custom node rendering
  const nodeCanvasObject = useCallback((node: GraphNode, ctx: CanvasRenderingContext2D, globalScale: number) => {
    const isSelected = selectedAgentId === node.id
    const isHovered = hoveredNode === node.id
    const isConnected = connectedNodeIds.has(node.id)
    const isHighlighted = selectedAgentId !== null && !isConnected

    // Calculate node size based on influence
    const baseRadius = 4 + node.influence * 8
    const scale = isHovered ? 1.3 : 1
    const radius = baseRadius * scale

    // Dim non-connected nodes when something is selected
    const alpha = isHighlighted ? 0.3 : 1

    // Draw mood glow (outer ring)
    const moodColor = getMoodColor(node.mood)
    ctx.globalAlpha = alpha
    ctx.fillStyle = moodColor
    ctx.beginPath()
    ctx.arc(node.x!, node.y!, radius + 4, 0, 2 * Math.PI)
    ctx.fill()

    // Draw main node (archetype color)
    const archetypeConfig = getArchetypeConfig(node.archetype)
    ctx.fillStyle = archetypeConfig.color
    ctx.beginPath()
    ctx.arc(node.x!, node.y!, radius, 0, 2 * Math.PI)
    ctx.fill()

    // Draw selection ring
    if (isSelected) {
      const pulseScale = 1 + 0.1 * Math.sin(Date.now() / 200)
      ctx.strokeStyle = '#e07a4a'
      ctx.lineWidth = 3 / globalScale
      ctx.beginPath()
      ctx.arc(node.x!, node.y!, (radius + 6) * pulseScale, 0, 2 * Math.PI)
      ctx.stroke()
    }

    // Draw hub indicator (small star/diamond)
    if (node.isHub) {
      ctx.fillStyle = '#FCD34D'
      const starSize = 4 / globalScale
      ctx.beginPath()
      ctx.moveTo(node.x!, node.y! - starSize)
      ctx.lineTo(node.x! + starSize * 0.5, node.y! - starSize * 0.3)
      ctx.lineTo(node.x! + starSize, node.y!)
      ctx.lineTo(node.x! + starSize * 0.5, node.y! + starSize * 0.3)
      ctx.lineTo(node.x!, node.y! + starSize)
      ctx.lineTo(node.x! - starSize * 0.5, node.y! + starSize * 0.3)
      ctx.lineTo(node.x! - starSize, node.y!)
      ctx.lineTo(node.x! - starSize * 0.5, node.y! - starSize * 0.3)
      ctx.closePath()
      ctx.fill()
    }

    ctx.globalAlpha = 1
  }, [selectedAgentId, hoveredNode, connectedNodeIds])

  // Custom link rendering with animated pulses
  const linkCanvasObject = useCallback((link: GraphLink, ctx: CanvasRenderingContext2D, globalScale: number) => {
    const source = link.source as GraphNode
    const target = link.target as GraphNode
    if (!source.x || !source.y || !target.x || !target.y) return

    const isConnected = selectedAgentId !== null && (
      connectedNodeIds.has(source.id) && connectedNodeIds.has(target.id)
    )
    const alpha = selectedAgentId !== null ? (isConnected ? 0.6 : 0.1) : 0.2

    // Draw edge line
    ctx.strokeStyle = `rgba(64, 64, 64, ${alpha})`
    ctx.lineWidth = 1 / globalScale
    ctx.beginPath()
    ctx.moveTo(source.x, source.y)
    ctx.lineTo(target.x, target.y)
    ctx.stroke()

    // Draw animated pulse
    if (showPulses && alpha > 0.1) {
      const offset = (link.index ?? 0) * 0.15
      const t = ((Date.now() / 2000) + offset) % 1

      const pulseX = source.x + (target.x - source.x) * t
      const pulseY = source.y + (target.y - source.y) * t

      const pulseAlpha = (1 - t) * alpha * 1.5
      ctx.fillStyle = `rgba(224, 122, 74, ${pulseAlpha})`
      ctx.beginPath()
      ctx.arc(pulseX, pulseY, 2 / globalScale, 0, 2 * Math.PI)
      ctx.fill()
    }
  }, [selectedAgentId, connectedNodeIds, showPulses])

  // Node tooltip
  const nodeLabel = useCallback((node: GraphNode) => {
    return `Agent #${node.id}\n${node.archetype}\nMood: ${node.mood.toFixed(2)}\nInfluence: ${(node.influence * 100).toFixed(0)}%`
  }, [])

  return (
    <div ref={containerRef} className="w-full h-full">
      <ForceGraph2D
        ref={graphRef}
        graphData={graphData}
        width={dimensions.width}
        height={dimensions.height}
        nodeCanvasObject={nodeCanvasObject}
        nodePointerAreaPaint={(node, color, ctx) => {
          const radius = 4 + (node as GraphNode).influence * 8
          ctx.fillStyle = color
          ctx.beginPath()
          ctx.arc(node.x!, node.y!, radius + 4, 0, 2 * Math.PI)
          ctx.fill()
        }}
        linkCanvasObject={linkCanvasObject}
        onNodeClick={handleNodeClick}
        onNodeHover={handleNodeHover}
        nodeLabel={nodeLabel}
        cooldownTicks={100}
        d3VelocityDecay={0.3}
        d3AlphaDecay={0.02}
        enableNodeDrag={false}
        minZoom={0.5}
        maxZoom={4}
      />
    </div>
  )
}
