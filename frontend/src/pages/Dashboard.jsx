import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { knowledgeApi, feynmanApi, reviewsApi } from '../api/client'
import KnowledgeGraph from '../components/KnowledgeGraph'
import RecommendationList from '../components/RecommendationList'

function StatCard({ label, value, subtext, color }) {
  return (
    <div style={{
      background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)',
      padding: '1.5rem', textAlign: 'center',
    }}>
      <div style={{ fontSize: '2rem', fontWeight: 800, color: color || 'var(--text-primary)', letterSpacing: '-1px' }}>
        {value}
      </div>
      <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
        {label}
      </div>
      {subtext && <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>{subtext}</div>}
    </div>
  )
}

function MasteryBar({ name, score, bloomLevel }) {
  const bloomColors = {
    remember: '#ff6b6b', understand: '#fdcb6e', apply: '#00cec9',
    analyze: '#6c5ce7', evaluate: '#a29bfe', create: '#55efc4', none: '#606080',
  }
  const barColor = score >= 0.7 ? 'var(--success)' : score >= 0.4 ? 'var(--warning)' : 'var(--danger)'

  return (
    <div style={{ marginBottom: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
        <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>{name}</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <span style={{
            fontSize: '0.65rem', fontWeight: 600, textTransform: 'uppercase',
            color: bloomColors[bloomLevel] || 'var(--text-muted)',
          }}>{bloomLevel}</span>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: barColor }}>{Math.round(score * 100)}%</span>
        </div>
      </div>
      <div style={{ height: '8px', background: 'var(--bg-secondary)', borderRadius: '4px', overflow: 'hidden' }}>
        <div style={{
          height: '100%', width: `${score * 100}%`, background: barColor,
          borderRadius: '4px', transition: 'width 0.8s ease',
        }} />
      </div>
    </div>
  )
}

function SessionCard({ session, onClick }) {
  return (
    <div onClick={onClick} style={{
      background: 'var(--bg-card)', borderRadius: '12px', border: '1px solid var(--border)',
      padding: '1rem 1.25rem', cursor: 'pointer', transition: 'all 0.2s',
    }}
      onMouseEnter={(e) => e.currentTarget.style.borderColor = 'var(--accent)'}
      onMouseLeave={(e) => e.currentTarget.style.borderColor = 'var(--border)'}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <div style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)' }}>{session.video_title}</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
            {new Date(session.created_at).toLocaleDateString()} &middot; {Object.keys(session.concept_scores).length} concepts
          </div>
        </div>
        <div style={{ textAlign: 'right' }}>
          <div style={{
            fontSize: '1.1rem', fontWeight: 700,
            color: session.average_mastery >= 0.7 ? 'var(--success)' : session.average_mastery >= 0.4 ? 'var(--warning)' : 'var(--danger)',
          }}>{Math.round(session.average_mastery * 100)}%</div>
          <div style={{
            fontSize: '0.65rem', fontWeight: 600, textTransform: 'uppercase',
            color: session.status === 'completed' ? 'var(--success)' : 'var(--accent-light)',
          }}>{session.status}</div>
        </div>
      </div>
    </div>
  )
}

export default function Dashboard() {
  const navigate = useNavigate()
  const [dashboard, setDashboard] = useState(null)
  const [sessions, setSessions] = useState([])
  const [graphData, setGraphData] = useState(null)
  const [recommendations, setRecommendations] = useState([])
  const [reviews, setReviews] = useState({ due: [], upcoming: [] })
  const [loading, setLoading] = useState(true)
  const graphContainerRef = useRef(null)
  const [graphWidth, setGraphWidth] = useState(550)

  useEffect(() => {
    Promise.all([
      knowledgeApi.getDashboard(),
      feynmanApi.listSessions(),
      knowledgeApi.getGlobalGraph(),
      knowledgeApi.getRecommendations(),
      reviewsApi.getReviews(1).catch(() => ({ data: { due: [], upcoming: [] } })),
    ]).then(([dashRes, sessRes, graphRes, recRes, revRes]) => {
      setDashboard(dashRes.data)
      setSessions(sessRes.data)
      setGraphData(graphRes.data)
      setRecommendations(recRes.data)
      setReviews(revRes.data)
      setLoading(false)
    })
  }, [])

  useEffect(() => {
    if (graphContainerRef.current) {
      setGraphWidth(graphContainerRef.current.offsetWidth - 40)
    }
  }, [loading])

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>Loading dashboard...</div>
  }

  return (
    <div className="fade-in">
      <h1 style={{ fontSize: '1.8rem', fontWeight: 800, marginBottom: '2rem', letterSpacing: '-0.5px' }}>
        Learning Dashboard
      </h1>

      {/* Stats grid */}
      <div style={{
        display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
        gap: '1rem', marginBottom: '2rem',
      }}>
        <StatCard
          label="Average Mastery"
          value={`${Math.round(dashboard.average_mastery * 100)}%`}
          color={dashboard.average_mastery >= 0.7 ? 'var(--success)' : dashboard.average_mastery >= 0.4 ? 'var(--warning)' : 'var(--danger)'}
        />
        <StatCard label="Videos Watched" value={`${dashboard.videos_watched}/${dashboard.total_videos}`} color="var(--accent-light)" />
        <StatCard label="Concepts Learned" value={dashboard.learned_concepts} subtext={`of ${dashboard.total_concepts} total`} color="var(--success)" />
        <StatCard label="Concepts Mastered" value={dashboard.mastered_concepts} subtext="score >= 70%" color="var(--success)" />
        <StatCard label="Sessions" value={dashboard.sessions_completed} color="var(--accent-light)" />
      </div>

      {/* Knowledge Graph - full width */}
      <div ref={graphContainerRef} style={{
        background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)',
        padding: '1.5rem', marginBottom: '1.5rem', overflow: 'hidden',
      }}>
        <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '1rem' }}>
          Knowledge Graph
        </h3>
        <KnowledgeGraph data={graphData} width={graphWidth} height={350} />
      </div>

      {/* Upcoming Reviews */}
      {(reviews.due.length > 0 || reviews.upcoming.length > 0) && (
        <div style={{
          background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)',
          padding: '1.5rem', marginBottom: '1.5rem',
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-secondary)', margin: 0 }}>
              Spaced Repetition Reviews
            </h3>
            {reviews.due.length > 0 && (
              <span style={{
                fontSize: '0.75rem', fontWeight: 700, background: 'var(--danger)',
                color: 'white', padding: '0.2rem 0.75rem', borderRadius: 20,
              }}>
                {reviews.due.length} due now
              </span>
            )}
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
            {reviews.due.map((r) => (
              <div key={r.id} onClick={() => navigate(`/review/${r.id}`)} style={{
                display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                padding: '0.875rem 1rem', borderRadius: 10,
                background: 'rgba(225, 112, 85, 0.08)', border: '1px solid rgba(225, 112, 85, 0.2)',
                cursor: 'pointer', transition: 'all 0.2s',
              }}
                onMouseEnter={e => e.currentTarget.style.borderColor = 'var(--danger)'}
                onMouseLeave={e => e.currentTarget.style.borderColor = 'rgba(225, 112, 85, 0.2)'}
              >
                <div>
                  <div style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                    {r.concept_name}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                    {r.video_title} &middot; {r.type.replace('_', ' ')}
                  </div>
                </div>
                <span style={{
                  fontSize: '0.75rem', fontWeight: 700, color: 'var(--danger)',
                  background: 'rgba(225, 112, 85, 0.12)', padding: '0.25rem 0.75rem', borderRadius: 6,
                }}>
                  Review Now
                </span>
              </div>
            ))}

            {reviews.upcoming.map((r) => {
              const scheduledDate = new Date(r.scheduled_at)
              const now = new Date()
              const diffMs = scheduledDate - now
              const diffHours = Math.max(0, Math.round(diffMs / (1000 * 60 * 60)))
              const diffMins = Math.max(0, Math.round(diffMs / (1000 * 60)))
              const timeLabel = diffHours >= 24
                ? `in ${Math.round(diffHours / 24)}d`
                : diffHours >= 1
                ? `in ${diffHours}h`
                : `in ${diffMins}m`

              return (
                <div key={r.id} style={{
                  display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                  padding: '0.875rem 1rem', borderRadius: 10,
                  background: 'var(--bg-secondary)', border: '1px solid var(--border)',
                }}>
                  <div>
                    <div style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                      {r.concept_name}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                      {r.video_title}
                    </div>
                  </div>
                  <span style={{
                    fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)',
                    background: 'var(--bg-primary)', padding: '0.25rem 0.75rem', borderRadius: 6,
                  }}>
                    {timeLabel}
                  </span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Recommendations */}
        <div style={{
          background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)', padding: '1.5rem',
        }}>
          <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
            Recommended Next
          </h3>
          <RecommendationList recommendations={recommendations} />
        </div>

        {/* Concept mastery */}
        <div style={{
          background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)', padding: '1.5rem',
        }}>
          <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
            Concept Mastery Scores
          </h3>
          {dashboard.concept_scores.length > 0 ? (
            dashboard.concept_scores.map((c) => (
              <MasteryBar key={c.name} name={c.name} score={c.mastery_score} bloomLevel={c.bloom_level_reached} />
            ))
          ) : (
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textAlign: 'center', padding: '2rem 0' }}>
              Complete a Feynman session to see your mastery scores
            </p>
          )}
        </div>
      </div>

      {/* Recent sessions */}
      <div style={{
        background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)', padding: '1.5rem',
      }}>
        <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
          Recent Sessions
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {sessions.length > 0 ? (
            sessions.map((s) => (
              <SessionCard key={s.id} session={s} onClick={() => navigate(`/feynman/${s.id}`)} />
            ))
          ) : (
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textAlign: 'center', padding: '2rem 0' }}>
              No sessions yet. Watch a video and start teaching!
            </p>
          )}
        </div>
      </div>

      {/* Bloom's Legend */}
      <div style={{
        marginTop: '1.5rem', background: 'var(--bg-card)', borderRadius: '16px',
        border: '1px solid var(--border)', padding: '1.25rem',
      }}>
        <h3 style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
          Bloom's Taxonomy Levels
        </h3>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          {[
            { level: 'Remember', color: '#ff6b6b', desc: 'Recall facts' },
            { level: 'Understand', color: '#fdcb6e', desc: 'Explain ideas' },
            { level: 'Apply', color: '#00cec9', desc: 'Use in new situations' },
            { level: 'Analyze', color: '#6c5ce7', desc: 'Draw connections' },
            { level: 'Evaluate', color: '#a29bfe', desc: 'Justify decisions' },
            { level: 'Create', color: '#55efc4', desc: 'Produce new work' },
          ].map(({ level, color, desc }) => (
            <div key={level} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <div style={{ width: '10px', height: '10px', borderRadius: '3px', background: color }} />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                <strong style={{ color }}>{level}</strong> — {desc}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
