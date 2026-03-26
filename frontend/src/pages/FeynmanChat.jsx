import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { feynmanApi } from '../api/client'

/* ── Score Card ── shown after each learner answer */
function ScoreCard({ turn, isLatest }) {
  const score = turn.mastery_score || 0
  const isGood = score >= 0.7
  const isOkay = score >= 0.4 && score < 0.7
  const barColor = isGood ? 'var(--success)' : isOkay ? 'var(--warning)' : 'var(--danger)'
  const bgColor = isGood ? 'var(--success-glow)' : isOkay ? 'rgba(253,203,110,0.1)' : 'var(--danger-glow)'
  const label = isGood ? 'Great understanding!' : isOkay ? 'Partial understanding' : 'Needs improvement'

  const bloomColors = {
    remember: '#ff6b6b', understand: '#fdcb6e', apply: '#00cec9',
    analyze: '#6c5ce7', evaluate: '#a29bfe', create: '#55efc4',
  }

  return (
    <div className={isLatest ? 'slide-up' : ''} style={{
      margin: '0.5rem 2rem 1rem',
      padding: '1rem 1.25rem',
      background: bgColor,
      borderRadius: '12px',
      border: `1px solid ${barColor}33`,
    }}>
      {/* Score header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.6rem' }}>
        <span style={{ fontSize: '0.75rem', fontWeight: 700, color: barColor, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
          {label}
        </span>
        <span style={{ fontSize: '1.1rem', fontWeight: 800, color: barColor }}>
          {Math.round(score * 100)}%
        </span>
      </div>

      {/* Progress bar */}
      <div style={{ height: '6px', background: 'rgba(255,255,255,0.1)', borderRadius: '3px', overflow: 'hidden', marginBottom: '0.75rem' }}>
        <div style={{ height: '100%', width: `${score * 100}%`, background: barColor, borderRadius: '3px', transition: 'width 0.6s ease' }} />
      </div>

      <div style={{ display: 'flex', gap: '1.5rem', fontSize: '0.75rem' }}>
        {/* Bloom's level */}
        <div>
          <span style={{ color: 'var(--text-muted)' }}>Depth: </span>
          <span style={{ fontWeight: 700, color: bloomColors[turn.bloom_level] || 'var(--text-muted)', textTransform: 'uppercase', fontSize: '0.7rem' }}>
            {turn.bloom_level || 'none'}
          </span>
        </div>

        {/* Points covered */}
        {turn.points_covered && turn.points_covered.length > 0 && (
          <div style={{ color: 'var(--success)' }}>
            {turn.points_covered.length} point{turn.points_covered.length > 1 ? 's' : ''} covered
          </div>
        )}

        {/* Gaps */}
        {turn.gaps && turn.gaps.length > 0 && (
          <div style={{ color: 'var(--danger)' }}>
            {turn.gaps.length} gap{turn.gaps.length > 1 ? 's' : ''} found
          </div>
        )}
      </div>

      {/* Gaps detail */}
      {turn.gaps && turn.gaps.length > 0 && (
        <div style={{ marginTop: '0.6rem', paddingTop: '0.6rem', borderTop: '1px solid rgba(255,255,255,0.05)' }}>
          <div style={{ fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '0.3rem' }}>Gaps:</div>
          {turn.gaps.map((gap, i) => (
            <div key={i} style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', paddingLeft: '0.5rem', marginBottom: '0.15rem' }}>
              &bull; {gap}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

/* ── Guidance Message ── teaching/correction from AI */
function GuidanceMessage({ turn, isLatest }) {
  return (
    <div className={isLatest ? 'slide-up' : ''} style={{
      display: 'flex',
      justifyContent: 'flex-start',
      marginBottom: '1rem',
    }}>
      <div style={{
        maxWidth: '75%',
        padding: '1rem 1.25rem',
        borderRadius: '4px 16px 16px 16px',
        background: 'linear-gradient(135deg, rgba(253,203,110,0.12), rgba(255,107,107,0.08))',
        border: '1px solid rgba(253,203,110,0.25)',
        fontSize: '0.9rem',
        lineHeight: 1.7,
        whiteSpace: 'pre-wrap',
      }}>
        <div style={{
          fontSize: '0.7rem',
          fontWeight: 700,
          color: 'var(--warning)',
          marginBottom: '0.4rem',
          textTransform: 'uppercase',
          letterSpacing: '0.5px',
          display: 'flex',
          alignItems: 'center',
          gap: '0.4rem',
        }}>
          <span style={{ fontSize: '0.85rem' }}>&#9888;</span>
          Guidance — {turn.concept}
        </div>
        <div style={{ color: 'var(--text-primary)' }}>{turn.message}</div>
      </div>
    </div>
  )
}

/* ── AI Chat Message ── questions, transitions, summaries */
function AIMessage({ turn, isLatest }) {
  const isSummary = turn.type === 'summary'
  const isTransition = turn.type === 'transition'

  return (
    <div className={isLatest ? 'slide-up' : ''} style={{
      display: 'flex',
      justifyContent: 'flex-start',
      marginBottom: '1rem',
    }}>
      <div style={{
        maxWidth: '75%',
        padding: '1rem 1.25rem',
        borderRadius: '4px 16px 16px 16px',
        background: isSummary ? 'linear-gradient(135deg, rgba(0,206,201,0.12), rgba(108,92,231,0.08))' :
                    isTransition ? 'rgba(108,92,231,0.08)' : 'var(--bg-card)',
        border: isSummary ? '1px solid rgba(0,206,201,0.3)' :
                isTransition ? '1px solid rgba(108,92,231,0.2)' : '1px solid var(--border)',
        color: 'var(--text-primary)',
        fontSize: '0.9rem',
        lineHeight: 1.7,
        whiteSpace: 'pre-wrap',
      }}>
        <div style={{
          fontSize: '0.7rem',
          fontWeight: 600,
          color: isSummary ? 'var(--success)' : isTransition ? 'var(--accent-light)' : 'var(--accent-light)',
          marginBottom: '0.4rem',
          textTransform: 'uppercase',
          letterSpacing: '0.5px',
        }}>
          {isSummary ? 'Session Summary' :
           isTransition ? 'Moving on' :
           `AI Intern${turn.concept ? ` | ${turn.concept}` : ''}`}
        </div>
        {turn.message}
      </div>
    </div>
  )
}

/* ── Learner Message ── */
function LearnerMessage({ turn, isLatest }) {
  return (
    <div className={isLatest ? 'slide-up' : ''} style={{
      display: 'flex',
      justifyContent: 'flex-end',
      marginBottom: '0.5rem',
    }}>
      <div style={{
        maxWidth: '75%',
        padding: '1rem 1.25rem',
        borderRadius: '16px 4px 16px 16px',
        background: 'var(--accent)',
        color: 'white',
        fontSize: '0.9rem',
        lineHeight: 1.7,
        whiteSpace: 'pre-wrap',
      }}>
        {turn.message}
      </div>
    </div>
  )
}

/* ── Turn Router ── renders the right component per turn type */
function ChatTurn({ turn, isLatest }) {
  if (turn.role === 'score_card') return <ScoreCard turn={turn} isLatest={isLatest} />
  if (turn.role === 'guidance') return <GuidanceMessage turn={turn} isLatest={isLatest} />
  if (turn.role === 'learner') return <LearnerMessage turn={turn} isLatest={isLatest} />
  if (turn.role === 'ai') return <AIMessage turn={turn} isLatest={isLatest} />
  return null
}

/* ── Sidebar ── */
function ConceptScoreSidebar({ conceptScores }) {
  const entries = Object.entries(conceptScores)
  if (entries.length === 0) return null

  const bloomColors = {
    remember: '#ff6b6b', understand: '#fdcb6e', apply: '#00cec9',
    analyze: '#6c5ce7', evaluate: '#a29bfe', create: '#55efc4',
  }

  return (
    <div style={{
      background: 'var(--bg-card)',
      borderRadius: '16px',
      border: '1px solid var(--border)',
      padding: '1.25rem',
      marginBottom: '1rem',
    }}>
      <h3 style={{
        fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-secondary)',
        textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '1rem',
      }}>
        Concept Mastery
      </h3>
      {entries.map(([name, data]) => (
        <div key={name} style={{ marginBottom: '0.85rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-primary)' }}>{name}</span>
            <span style={{
              fontSize: '0.7rem', fontWeight: 700,
              color: data.mastery_score >= 0.7 ? 'var(--success)' : data.mastery_score >= 0.4 ? 'var(--warning)' : 'var(--danger)',
            }}>
              {Math.round(data.mastery_score * 100)}%
            </span>
          </div>
          <div style={{ height: '6px', background: 'var(--bg-secondary)', borderRadius: '3px', overflow: 'hidden' }}>
            <div style={{
              height: '100%', width: `${data.mastery_score * 100}%`,
              background: data.mastery_score >= 0.7 ? 'var(--success)' : data.mastery_score >= 0.4 ? 'var(--warning)' : 'var(--danger)',
              borderRadius: '3px', transition: 'width 0.5s ease',
            }} />
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.3rem' }}>
            <span style={{
              fontSize: '0.65rem', fontWeight: 600, textTransform: 'uppercase',
              color: bloomColors[data.bloom_level] || 'var(--text-muted)',
            }}>
              {data.bloom_level}
            </span>
            {data.guidance_given && (
              <span style={{ fontSize: '0.65rem', color: 'var(--warning)' }}>guided</span>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}

/* ── Main Page ── */
export default function FeynmanChat() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const [session, setSession] = useState(null)
  const [message, setMessage] = useState('')
  const [sending, setSending] = useState(false)
  const [loading, setLoading] = useState(true)
  const chatEndRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    feynmanApi.getSession(sessionId).then((res) => {
      setSession(res.data)
      setLoading(false)
    })
  }, [sessionId])

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [session?.turns])

  useEffect(() => {
    if (!sending && session?.status === 'active') {
      inputRef.current?.focus()
    }
  }, [sending, session?.status])

  const handleSend = async () => {
    if (!message.trim() || sending) return
    const userMessage = message.trim()
    setMessage('')
    setSending(true)

    // Optimistic update: add user message immediately
    setSession((prev) => ({
      ...prev,
      turns: [...prev.turns, { role: 'learner', message: userMessage }],
    }))

    try {
      const res = await feynmanApi.respond(parseInt(sessionId), userMessage)
      setSession((prev) => ({ ...prev, ...res.data }))
    } catch (err) {
      console.error(err)
      setSession((prev) => ({
        ...prev,
        turns: [...prev.turns, { role: 'ai', type: 'question', message: 'Sorry, something went wrong. Please try again.' }],
      }))
    } finally {
      setSending(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>Loading session...</div>
  }

  const isCompleted = session.status === 'completed'

  return (
    <div style={{ display: 'flex', gap: '1.5rem', height: 'calc(100vh - 130px)' }}>
      {/* Sidebar */}
      <div style={{ width: '280px', flexShrink: 0 }}>
        <div style={{
          background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)',
          padding: '1.25rem', marginBottom: '1rem',
        }}>
          <h3 style={{
            fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-secondary)',
            textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '0.5rem',
          }}>Session</h3>
          <p style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)' }}>{session.video_title}</p>
          <div style={{ marginTop: '0.75rem', display: 'flex', gap: '0.75rem', fontSize: '0.8rem' }}>
            <span style={{ color: 'var(--text-muted)' }}>
              Concept {Math.min(session.current_concept_index + 1, session.total_concepts)}/{session.total_concepts}
            </span>
            <span style={{ color: isCompleted ? 'var(--success)' : 'var(--accent-light)', fontWeight: 600 }}>
              {isCompleted ? 'Completed' : session.current_concept}
            </span>
          </div>
        </div>

        <ConceptScoreSidebar conceptScores={session.concept_scores} />

        {isCompleted && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <button onClick={() => navigate('/')} style={{
              padding: '0.75rem', borderRadius: '10px', border: 'none',
              background: 'var(--gradient-1)', color: 'white', fontWeight: 600, fontSize: '0.85rem', cursor: 'pointer',
            }}>Back to Videos</button>
            <button onClick={() => navigate('/dashboard')} style={{
              padding: '0.75rem', borderRadius: '10px', border: '1px solid var(--border)',
              background: 'transparent', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem', cursor: 'pointer',
            }}>View Dashboard</button>
          </div>
        )}
      </div>

      {/* Chat area */}
      <div style={{
        flex: 1, display: 'flex', flexDirection: 'column',
        background: 'var(--bg-chat)', borderRadius: '16px', border: '1px solid var(--border)', overflow: 'hidden',
      }}>
        {/* Header */}
        <div style={{
          padding: '1rem 1.5rem', borderBottom: '1px solid var(--border)', background: 'var(--bg-card)',
        }}>
          <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>Feynman Session</span>
          <span style={{ marginLeft: '0.75rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Teach our AI intern what you learned
          </span>
        </div>

        {/* Messages */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem' }}>
          {session.turns.map((turn, i) => (
            <ChatTurn key={i} turn={turn} isLatest={i === session.turns.length - 1} />
          ))}
          {sending && (
            <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: '1rem' }}>
              <div style={{
                padding: '1rem 1.25rem', borderRadius: '4px 16px 16px 16px',
                background: 'var(--bg-card)', border: '1px solid var(--border)',
                color: 'var(--text-muted)', fontSize: '0.85rem', animation: 'pulse 1.5s infinite',
              }}>
                Analyzing your explanation...
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Input */}
        {!isCompleted && (
          <div style={{ padding: '1rem 1.5rem', borderTop: '1px solid var(--border)', background: 'var(--bg-card)' }}>
            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <textarea
                ref={inputRef}
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Explain the concept in your own words..."
                disabled={sending}
                rows={2}
                style={{
                  flex: 1, padding: '0.75rem 1rem', borderRadius: '12px',
                  border: '1px solid var(--border)', background: 'var(--bg-secondary)',
                  color: 'var(--text-primary)', fontSize: '0.9rem', resize: 'none',
                  fontFamily: 'inherit', outline: 'none', transition: 'border-color 0.2s',
                }}
                onFocus={(e) => e.target.style.borderColor = 'var(--accent)'}
                onBlur={(e) => e.target.style.borderColor = 'var(--border)'}
              />
              <button
                onClick={handleSend}
                disabled={!message.trim() || sending}
                style={{
                  padding: '0 1.25rem', borderRadius: '12px', border: 'none',
                  background: message.trim() && !sending ? 'var(--accent)' : 'var(--border)',
                  color: message.trim() && !sending ? 'white' : 'var(--text-muted)',
                  fontWeight: 700, fontSize: '0.85rem',
                  cursor: message.trim() && !sending ? 'pointer' : 'not-allowed',
                  transition: 'all 0.2s', alignSelf: 'flex-end', height: '42px',
                }}
              >Send</button>
            </div>
            <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.5rem', textAlign: 'center' }}>
              Press Enter to send, Shift+Enter for new line
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
