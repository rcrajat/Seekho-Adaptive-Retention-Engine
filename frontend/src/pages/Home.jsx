import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { videosApi, knowledgeApi, reviewsApi } from '../api/client'
import RecommendationList from '../components/RecommendationList'

const topicColors = {
  'Marketing Fundamentals': '#6c5ce7',
  'Search Engine Optimization': '#00cec9',
  'Social Media Marketing': '#e84393',
  'Marketing Analytics': '#fdcb6e',
}

function VideoCard({ video, onClick }) {
  const color = topicColors[video.topic] || '#6c5ce7'

  return (
    <div
      onClick={onClick}
      className="fade-in"
      style={{
        background: 'var(--bg-card)',
        borderRadius: '16px',
        border: '1px solid var(--border)',
        overflow: 'hidden',
        cursor: 'pointer',
        transition: 'all 0.3s ease',
        position: 'relative',
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.transform = 'translateY(-4px)'
        e.currentTarget.style.borderColor = color
        e.currentTarget.style.boxShadow = `0 8px 30px ${color}22`
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.transform = 'translateY(0)'
        e.currentTarget.style.borderColor = 'var(--border)'
        e.currentTarget.style.boxShadow = 'none'
      }}
    >
      {/* Color bar at top */}
      <div style={{ height: '4px', background: color }} />

      <div style={{ padding: '1.5rem' }}>
        {/* Topic tag */}
        <span style={{
          fontSize: '0.7rem',
          fontWeight: 600,
          textTransform: 'uppercase',
          letterSpacing: '0.5px',
          color: color,
          background: `${color}18`,
          padding: '0.25rem 0.75rem',
          borderRadius: '20px',
        }}>
          {video.topic}
        </span>

        <h3 style={{
          fontSize: '1.15rem',
          fontWeight: 700,
          marginTop: '0.75rem',
          lineHeight: 1.3,
          color: 'var(--text-primary)',
        }}>
          {video.title}
        </h3>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '1rem',
          marginTop: '1rem',
          fontSize: '0.8rem',
          color: 'var(--text-muted)',
        }}>
          <span>{video.concept_count || '?'} concepts</span>
          {video.watched && (
            <span style={{
              color: 'var(--success)',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
            }}>
              Watched
            </span>
          )}
        </div>

        <div style={{
          marginTop: '1rem',
          padding: '0.75rem',
          background: 'var(--bg-secondary)',
          borderRadius: '10px',
          fontSize: '0.8rem',
          color: 'var(--text-secondary)',
          textAlign: 'center',
        }}>
          {video.watched ? 'Review or Practice' : 'Start Learning'}
        </div>
      </div>
    </div>
  )
}

export default function Home() {
  const [videos, setVideos] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [dueReviews, setDueReviews] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    Promise.all([
      videosApi.list(),
      knowledgeApi.getRecommendations(),
      reviewsApi.getReviews(1).catch(() => ({ data: { due: [], upcoming: [] } })),
    ]).then(([vidRes, recRes, revRes]) => {
      setVideos(vidRes.data)
      setRecommendations(recRes.data)
      setDueReviews(revRes.data.due || [])
      setLoading(false)
    })
  }, [])

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>
        Loading videos...
      </div>
    )
  }

  return (
    <div className="fade-in">
      {/* Hero */}
      <div style={{
        textAlign: 'center',
        marginBottom: '3rem',
        padding: '2rem 0',
      }}>
        <h1 style={{
          fontSize: '2.2rem',
          fontWeight: 800,
          letterSpacing: '-1px',
          marginBottom: '0.75rem',
        }}>
          Learn by <span style={{
            background: 'var(--gradient-1)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
          }}>Teaching</span>
        </h1>
        <p style={{
          fontSize: '1.05rem',
          color: 'var(--text-secondary)',
          maxWidth: '500px',
          margin: '0 auto',
          lineHeight: 1.6,
        }}>
          Watch a video, then teach our AI intern what you learned.
          The Feynman Technique — powered by AI.
        </p>
      </div>

      {/* Due reviews banner */}
      {dueReviews.length > 0 && (
        <div style={{
          background: 'linear-gradient(135deg, rgba(225, 112, 85, 0.08), rgba(108, 92, 231, 0.08))',
          border: '1px solid rgba(225, 112, 85, 0.25)',
          borderRadius: 16, padding: '1.25rem 1.5rem', marginBottom: '2rem',
          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        }}>
          <div>
            <div style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
              You have {dueReviews.length} review{dueReviews.length > 1 ? 's' : ''} due
            </div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              Quick 30-second challenges to lock in your learning
            </div>
          </div>
          <button onClick={() => navigate(`/review/${dueReviews[0].id}`)} style={{
            padding: '0.6rem 1.5rem', background: 'var(--danger)', color: 'white',
            border: 'none', borderRadius: 8, cursor: 'pointer', fontWeight: 700,
            fontSize: '0.85rem', whiteSpace: 'nowrap',
          }}>
            Review Now
          </button>
        </div>
      )}

      {/* Recommendations - show only if there are any with priority > 0 */}
      {recommendations.filter(r => r.priority > 0.5).length > 0 && (
        <div style={{
          background: 'var(--bg-card)', borderRadius: '16px', border: '1px solid var(--border)',
          padding: '1.5rem', marginBottom: '2rem',
        }}>
          <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            Recommended For You
          </h2>
          <RecommendationList recommendations={recommendations.filter(r => r.priority > 0.5)} />
        </div>
      )}

      {/* Video grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
        gap: '1.5rem',
      }}>
        {videos.map((video) => (
          <VideoCard
            key={video.id}
            video={video}
            onClick={() => navigate(`/video/${video.id}`)}
          />
        ))}
      </div>
    </div>
  )
}
