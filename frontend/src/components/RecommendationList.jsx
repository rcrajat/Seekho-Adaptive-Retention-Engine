import { useNavigate } from 'react-router-dom'

export default function RecommendationList({ recommendations }) {
  const navigate = useNavigate()

  if (!recommendations || recommendations.length === 0) {
    return (
      <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textAlign: 'center', padding: '1.5rem 0' }}>
        Watch and practice more videos to get personalized recommendations
      </p>
    )
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
      {recommendations.map((rec, i) => (
        <div
          key={rec.video_id}
          onClick={() => navigate(`/video/${rec.video_id}`)}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '1rem',
            padding: '1rem 1.25rem',
            background: 'var(--bg-secondary)',
            borderRadius: '12px',
            border: '1px solid var(--border)',
            cursor: 'pointer',
            transition: 'all 0.2s',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.borderColor = 'var(--accent)'
            e.currentTarget.style.transform = 'translateX(4px)'
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.borderColor = 'var(--border)'
            e.currentTarget.style.transform = 'translateX(0)'
          }}
        >
          {/* Rank badge */}
          <div style={{
            width: '28px', height: '28px', borderRadius: '8px',
            background: i === 0 ? 'var(--gradient-1)' : 'var(--bg-card)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '0.75rem', fontWeight: 800,
            color: i === 0 ? 'white' : 'var(--text-muted)',
            flexShrink: 0,
          }}>
            {i + 1}
          </div>

          {/* Content */}
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{
              fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)',
              whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis',
            }}>
              {rec.title}
            </div>
            <div style={{
              fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem',
              lineHeight: 1.4,
            }}>
              {rec.reason}
            </div>
            {rec.reinforces_weak && rec.reinforces_weak.length > 0 && (
              <div style={{ display: 'flex', gap: '0.35rem', marginTop: '0.4rem', flexWrap: 'wrap' }}>
                {rec.reinforces_weak.slice(0, 3).map((w) => (
                  <span key={w.concept} style={{
                    fontSize: '0.6rem', padding: '0.15rem 0.5rem', borderRadius: '4px',
                    background: 'var(--danger-glow)', color: 'var(--danger)', fontWeight: 600,
                  }}>
                    {w.concept} ({Math.round(w.mastery * 100)}%)
                  </span>
                ))}
              </div>
            )}
          </div>

          {/* Mastery indicator */}
          <div style={{ textAlign: 'right', flexShrink: 0 }}>
            {rec.is_watched ? (
              <div style={{
                fontSize: '0.85rem', fontWeight: 700,
                color: rec.avg_mastery >= 0.7 ? 'var(--success)' :
                       rec.avg_mastery >= 0.4 ? 'var(--warning)' : 'var(--danger)',
              }}>
                {Math.round(rec.avg_mastery * 100)}%
              </div>
            ) : (
              <div style={{
                fontSize: '0.7rem', fontWeight: 600, color: 'var(--accent-light)',
                textTransform: 'uppercase',
              }}>
                New
              </div>
            )}
            <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>
              {rec.concept_count} concepts
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
