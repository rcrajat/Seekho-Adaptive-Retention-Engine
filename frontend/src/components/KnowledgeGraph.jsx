import { useRef, useCallback, useEffect, useState } from 'react'
import ForceGraph2D from 'react-force-graph-2d'

const videoColors = {
  1: '#6c5ce7',
  2: '#00cec9',
  3: '#e84393',
  4: '#fdcb6e',
}

function getMasteryColor(score) {
  if (score >= 0.7) return '#00cec9'
  if (score >= 0.4) return '#fdcb6e'
  if (score > 0) return '#ff6b6b'
  return '#404060'
}

export default function KnowledgeGraph({ data, width = 600, height = 400 }) {
  const fgRef = useRef()
  const [graphData, setGraphData] = useState({ nodes: [], links: [] })

  useEffect(() => {
    if (!data || !data.nodes) return

    const nodes = data.nodes.map((n) => ({
      id: n.id,
      name: n.name,
      description: n.description,
      videoId: n.video_id,
      videoTitle: n.video_title,
      mastery: n.mastery_score,
      bloomLevel: n.bloom_level_reached,
      color: getMasteryColor(n.mastery_score),
      borderColor: videoColors[n.video_id] || '#6c5ce7',
    }))

    const links = data.links.map((l) => ({
      source: l.source,
      target: l.target,
      relationship: l.relationship,
    }))

    setGraphData({ nodes, links })
  }, [data])

  useEffect(() => {
    if (fgRef.current && graphData.nodes.length > 0) {
      // Let physics settle then zoom to fit
      setTimeout(() => {
        fgRef.current.zoomToFit(400, 40)
      }, 500)
    }
  }, [graphData])

  const paintNode = useCallback((node, ctx) => {
    const size = 8 + node.mastery * 8
    const label = node.name

    // Outer ring (video color)
    ctx.beginPath()
    ctx.arc(node.x, node.y, size + 3, 0, 2 * Math.PI)
    ctx.fillStyle = node.borderColor + '44'
    ctx.fill()

    // Inner circle (mastery color)
    ctx.beginPath()
    ctx.arc(node.x, node.y, size, 0, 2 * Math.PI)
    ctx.fillStyle = node.color
    ctx.fill()

    // Mastery ring
    if (node.mastery > 0) {
      ctx.beginPath()
      ctx.arc(node.x, node.y, size + 1, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * node.mastery)
      ctx.strokeStyle = node.color
      ctx.lineWidth = 2
      ctx.stroke()
    }

    // Label
    ctx.font = '4px Inter, sans-serif'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'top'
    ctx.fillStyle = '#e8e8f0'
    ctx.fillText(label, node.x, node.y + size + 4)
  }, [])

  const paintLink = useCallback((link, ctx) => {
    ctx.beginPath()
    ctx.moveTo(link.source.x, link.source.y)
    ctx.lineTo(link.target.x, link.target.y)
    ctx.strokeStyle = link.relationship === 'prerequisite' ? '#6c5ce744' : '#ffffff22'
    ctx.lineWidth = 1
    ctx.stroke()

    // Arrow
    const dx = link.target.x - link.source.x
    const dy = link.target.y - link.source.y
    const len = Math.sqrt(dx * dx + dy * dy)
    if (len === 0) return
    const mx = link.source.x + dx * 0.65
    const my = link.source.y + dy * 0.65
    const arrowSize = 3
    const angle = Math.atan2(dy, dx)

    ctx.beginPath()
    ctx.moveTo(mx, my)
    ctx.lineTo(mx - arrowSize * Math.cos(angle - Math.PI / 6), my - arrowSize * Math.sin(angle - Math.PI / 6))
    ctx.lineTo(mx - arrowSize * Math.cos(angle + Math.PI / 6), my - arrowSize * Math.sin(angle + Math.PI / 6))
    ctx.closePath()
    ctx.fillStyle = '#6c5ce766'
    ctx.fill()
  }, [])

  if (!data || data.nodes.length === 0) {
    return (
      <div style={{
        height, display: 'flex', alignItems: 'center', justifyContent: 'center',
        color: 'var(--text-muted)', fontSize: '0.85rem',
      }}>
        Complete Feynman sessions to build your knowledge graph
      </div>
    )
  }

  return (
    <div style={{ position: 'relative' }}>
      <ForceGraph2D
        ref={fgRef}
        graphData={graphData}
        width={width}
        height={height}
        backgroundColor="transparent"
        nodeCanvasObject={paintNode}
        linkCanvasObject={paintLink}
        nodePointerAreaPaint={(node, color, ctx) => {
          const size = 8 + node.mastery * 8
          ctx.beginPath()
          ctx.arc(node.x, node.y, size + 5, 0, 2 * Math.PI)
          ctx.fillStyle = color
          ctx.fill()
        }}
        nodeLabel={(node) => `${node.name}\nMastery: ${Math.round(node.mastery * 100)}%\nVideo: ${node.videoTitle}\nBloom: ${node.bloomLevel}`}
        cooldownTicks={50}
        d3AlphaDecay={0.05}
        d3VelocityDecay={0.3}
        linkDirectionalArrowLength={4}
        linkDirectionalArrowRelPos={0.7}
      />

      {/* Legend */}
      <div style={{
        position: 'absolute', bottom: '8px', left: '8px',
        display: 'flex', gap: '0.75rem', fontSize: '0.65rem',
        color: 'var(--text-muted)', background: 'var(--bg-secondary)', padding: '0.4rem 0.6rem',
        borderRadius: '6px', border: '1px solid var(--border)',
      }}>
        {Object.entries({ 'Not started': '#404060', 'Weak (<40%)': '#ff6b6b', 'Moderate': '#fdcb6e', 'Mastered (>70%)': '#00cec9' }).map(([label, color]) => (
          <div key={label} style={{ display: 'flex', alignItems: 'center', gap: '3px' }}>
            <div style={{ width: 8, height: 8, borderRadius: '50%', background: color }} />
            {label}
          </div>
        ))}
      </div>
    </div>
  )
}
