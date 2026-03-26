import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { reviewsApi } from '../api/client'

const INTERVENTION_LABELS = {
  explain_simple: 'Explain Simply',
  scenario: 'Real-World Scenario',
  spot_error: 'Spot the Error',
  quick_recall: 'Quick Recall',
}

const INTERVENTION_ICONS = {
  explain_simple: '🧒',
  scenario: '💼',
  spot_error: '🔍',
  quick_recall: '⚡',
}

export default function ReviewPage() {
  const { interventionId } = useParams()
  const navigate = useNavigate()

  const [review, setReview] = useState(null)
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [response, setResponse] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadReview()
  }, [interventionId])

  async function loadReview() {
    try {
      setLoading(true)
      // Try to get existing detail first
      const { data } = await reviewsApi.getDetail(interventionId)
      if (data.content) {
        setReview(data)
        setLoading(false)
      } else {
        // Need to generate content
        setLoading(false)
        setGenerating(true)
        const genResult = await reviewsApi.generateContent(interventionId)
        setReview({ ...data, content: genResult.data.content })
        setGenerating(false)
      }
    } catch (err) {
      setError('Failed to load review. It may not exist.')
      setLoading(false)
      setGenerating(false)
    }
  }

  async function handleSubmit() {
    if (!response.trim()) return
    try {
      setSubmitting(true)
      const { data } = await reviewsApi.complete(interventionId, response)
      setResult(data)
    } catch (err) {
      setError('Failed to submit review. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
        <div style={{ textAlign: 'center' }}>
          <div className="loading-spinner" style={{ width: 40, height: 40, margin: '0 auto 1rem' }} />
          <p style={{ color: 'var(--text-secondary)' }}>Loading review...</p>
        </div>
      </div>
    )
  }

  if (error && !review) {
    return (
      <div style={{ maxWidth: 600, margin: '3rem auto', padding: '0 1.5rem', textAlign: 'center' }}>
        <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>😕</div>
        <h2 style={{ color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Review Not Found</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>{error}</p>
        <button onClick={() => navigate('/dashboard')} style={{
          padding: '0.75rem 2rem', background: 'var(--accent)', color: 'white',
          border: 'none', borderRadius: 8, cursor: 'pointer', fontWeight: 600,
        }}>
          Back to Dashboard
        </button>
      </div>
    )
  }

  const typeLabel = INTERVENTION_LABELS[review?.type] || 'Review'
  const typeIcon = INTERVENTION_ICONS[review?.type] || '🧠'

  // Result screen after submission
  if (result) {
    const score = result.mastery_score || 0
    const isGood = score >= 0.7
    const isOkay = score >= 0.4
    const barColor = isGood ? '#00b894' : isOkay ? '#fdcb6e' : '#e17055'
    const nextReview = result.next_review

    return (
      <div style={{ maxWidth: 600, margin: '2rem auto', padding: '0 1.5rem' }}>
        <div className="slide-up" style={{
          background: 'var(--card-bg)', borderRadius: 16, overflow: 'hidden',
          border: '1px solid var(--border)',
        }}>
          {/* Header */}
          <div style={{
            background: `linear-gradient(135deg, ${barColor}22, ${barColor}11)`,
            padding: '2rem', textAlign: 'center',
            borderBottom: `2px solid ${barColor}33`,
          }}>
            <div style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>
              {isGood ? '🎉' : isOkay ? '👍' : '💪'}
            </div>
            <h2 style={{ margin: 0, color: 'var(--text-primary)', fontSize: '1.4rem' }}>
              {isGood ? 'Excellent Memory!' : isOkay ? 'Good Progress!' : 'Keep Practicing!'}
            </h2>
          </div>

          <div style={{ padding: '1.5rem' }}>
            {/* Score */}
            <div style={{ marginBottom: '1.5rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.4rem' }}>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Mastery Score</span>
                <span style={{ fontSize: '0.85rem', fontWeight: 700, color: barColor }}>
                  {Math.round(score * 100)}%
                </span>
              </div>
              <div style={{
                height: 8, background: 'var(--bg-secondary)', borderRadius: 4, overflow: 'hidden',
              }}>
                <div style={{
                  width: `${score * 100}%`, height: '100%', background: barColor,
                  borderRadius: 4, transition: 'width 1s ease-out',
                }} />
              </div>
            </div>

            {/* Feedback */}
            <div style={{
              background: 'var(--bg-secondary)', padding: '1rem',
              borderRadius: 10, marginBottom: '1.5rem',
            }}>
              <p style={{ margin: 0, color: 'var(--text-primary)', lineHeight: 1.5 }}>
                {result.feedback}
              </p>
            </div>

            {/* Next review info */}
            {nextReview && (
              <div style={{
                background: 'rgba(108, 92, 231, 0.08)', padding: '1rem',
                borderRadius: 10, marginBottom: '1.5rem',
                border: '1px solid rgba(108, 92, 231, 0.15)',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span>📅</span>
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Next Review</div>
                    <div style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--accent)' }}>
                      In {nextReview.interval_hours < 1
                        ? `${Math.round(nextReview.interval_hours * 60)} minutes`
                        : nextReview.interval_hours < 24
                        ? `${Math.round(nextReview.interval_hours)} hours`
                        : `${Math.round(nextReview.interval_hours / 24)} days`
                      }
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
                      Memory stability: {nextReview.stability}x · Difficulty: {Math.round(nextReview.difficulty * 100)}%
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Actions */}
            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <button onClick={() => navigate('/dashboard')} style={{
                flex: 1, padding: '0.75rem', background: 'var(--bg-secondary)',
                color: 'var(--text-primary)', border: '1px solid var(--border)',
                borderRadius: 8, cursor: 'pointer', fontWeight: 600,
              }}>
                Dashboard
              </button>
              <button onClick={() => navigate('/')} style={{
                flex: 1, padding: '0.75rem', background: 'var(--accent)',
                color: 'white', border: 'none', borderRadius: 8,
                cursor: 'pointer', fontWeight: 600,
              }}>
                Continue Learning
              </button>
            </div>
          </div>
        </div>
      </div>
    )
  }

  // Main review challenge view
  return (
    <div style={{ maxWidth: 600, margin: '2rem auto', padding: '0 1.5rem' }}>
      {/* Back button */}
      <button onClick={() => navigate('/dashboard')} style={{
        background: 'none', border: 'none', color: 'var(--text-secondary)',
        cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '0.3rem',
        fontSize: '0.9rem', marginBottom: '1rem', padding: 0,
      }}>
        ← Back to Dashboard
      </button>

      <div className="slide-up" style={{
        background: 'var(--card-bg)', borderRadius: 16, overflow: 'hidden',
        border: '1px solid var(--border)',
      }}>
        {/* Header */}
        <div style={{
          background: 'linear-gradient(135deg, var(--accent), #a855f7)',
          padding: '1.5rem 1.5rem 1.25rem', color: 'white',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '1.5rem' }}>{typeIcon}</span>
            <span style={{
              fontSize: '0.75rem', background: 'rgba(255,255,255,0.2)',
              padding: '0.2rem 0.6rem', borderRadius: 20, fontWeight: 600,
            }}>
              {typeLabel}
            </span>
          </div>
          <h2 style={{ margin: 0, fontSize: '1.2rem', fontWeight: 700 }}>
            {review?.concept_name}
          </h2>
          <p style={{ margin: '0.3rem 0 0', fontSize: '0.85rem', opacity: 0.85 }}>
            from "{review?.video_title}"
          </p>
        </div>

        <div style={{ padding: '1.5rem' }}>
          {/* Timer indicator */}
          <div style={{
            display: 'flex', alignItems: 'center', gap: '0.5rem',
            marginBottom: '1rem', color: 'var(--text-secondary)', fontSize: '0.8rem',
          }}>
            <span>⏱</span> This should take about 30 seconds
          </div>

          {/* Challenge question */}
          {generating ? (
            <div style={{ textAlign: 'center', padding: '2rem' }}>
              <div className="loading-spinner" style={{ width: 32, height: 32, margin: '0 auto 1rem' }} />
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                Generating your challenge...
              </p>
            </div>
          ) : review?.content ? (
            <>
              <div style={{
                background: 'var(--bg-secondary)', padding: '1.25rem',
                borderRadius: 12, marginBottom: '1.25rem',
                borderLeft: '4px solid var(--accent)',
              }}>
                <p style={{
                  margin: 0, fontSize: '1rem', lineHeight: 1.6,
                  color: 'var(--text-primary)', fontWeight: 500,
                }}>
                  {review.content.question}
                </p>
              </div>

              {/* Hint toggle */}
              {review.content.hint && (
                <details style={{ marginBottom: '1.25rem' }}>
                  <summary style={{
                    cursor: 'pointer', fontSize: '0.85rem', color: 'var(--accent)',
                    fontWeight: 600, userSelect: 'none',
                  }}>
                    💡 Need a hint?
                  </summary>
                  <p style={{
                    margin: '0.5rem 0 0', fontSize: '0.85rem',
                    color: 'var(--text-secondary)', paddingLeft: '1.2rem',
                  }}>
                    {review.content.hint}
                  </p>
                </details>
              )}

              {/* Response input */}
              <textarea
                value={response}
                onChange={e => setResponse(e.target.value)}
                onKeyDown={e => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    handleSubmit()
                  }
                }}
                placeholder="Type your answer here..."
                disabled={submitting}
                style={{
                  width: '100%', minHeight: 100, padding: '0.875rem',
                  borderRadius: 10, border: '1.5px solid var(--border)',
                  background: 'var(--bg-primary)', color: 'var(--text-primary)',
                  fontSize: '0.95rem', lineHeight: 1.5, resize: 'vertical',
                  outline: 'none', fontFamily: 'inherit', boxSizing: 'border-box',
                  transition: 'border-color 0.2s',
                }}
                onFocus={e => e.target.style.borderColor = 'var(--accent)'}
                onBlur={e => e.target.style.borderColor = 'var(--border)'}
              />

              {/* Submit */}
              <button
                onClick={handleSubmit}
                disabled={!response.trim() || submitting}
                style={{
                  width: '100%', padding: '0.875rem', marginTop: '0.75rem',
                  background: !response.trim() || submitting ? 'var(--bg-secondary)' : 'var(--accent)',
                  color: !response.trim() || submitting ? 'var(--text-secondary)' : 'white',
                  border: 'none', borderRadius: 10, cursor: response.trim() && !submitting ? 'pointer' : 'default',
                  fontWeight: 700, fontSize: '0.95rem',
                  transition: 'all 0.2s',
                }}
              >
                {submitting ? 'Analyzing your answer...' : 'Submit Answer'}
              </button>

              {error && (
                <p style={{ color: 'var(--danger)', fontSize: '0.85rem', marginTop: '0.5rem' }}>
                  {error}
                </p>
              )}
            </>
          ) : null}
        </div>
      </div>
    </div>
  )
}
