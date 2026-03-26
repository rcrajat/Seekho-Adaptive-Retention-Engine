import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { videosApi, feynmanApi } from '../api/client'

export default function VideoWatch() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [video, setVideo] = useState(null)
  const [loading, setLoading] = useState(true)
  const [extracting, setExtracting] = useState(false)
  const [starting, setStarting] = useState(false)
  const [watched, setWatched] = useState(false)

  useEffect(() => {
    videosApi.get(id).then((res) => {
      setVideo(res.data)
      setWatched(res.data.watched)
      setLoading(false)
    })
  }, [id])

  const handleWatch = async () => {
    await videosApi.markWatched(id)
    setWatched(true)
  }

  const handleExtractAndStart = async () => {
    setExtracting(true)
    try {
      // Extract concepts first
      await videosApi.extractConcepts(id)
      setExtracting(false)

      // Start Feynman session
      setStarting(true)
      const res = await feynmanApi.start(parseInt(id))
      navigate(`/feynman/${res.data.session_id}`)
    } catch (err) {
      console.error(err)
      setExtracting(false)
      setStarting(false)
      alert('Error starting session. Make sure ANTHROPIC_API_KEY is set.')
    }
  }

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>Loading...</div>
  }

  return (
    <div className="fade-in" style={{ maxWidth: '800px', margin: '0 auto' }}>
      {/* Back button */}
      <button
        onClick={() => navigate('/')}
        style={{
          background: 'none',
          border: 'none',
          color: 'var(--text-secondary)',
          cursor: 'pointer',
          fontSize: '0.9rem',
          marginBottom: '1.5rem',
          padding: 0,
        }}
      >
        &larr; Back to Videos
      </button>

      {/* Video header */}
      <div style={{
        background: 'var(--bg-card)',
        borderRadius: '16px',
        border: '1px solid var(--border)',
        padding: '2rem',
        marginBottom: '1.5rem',
      }}>
        <span style={{
          fontSize: '0.7rem',
          fontWeight: 600,
          textTransform: 'uppercase',
          letterSpacing: '0.5px',
          color: 'var(--accent)',
          background: 'var(--accent-glow)',
          padding: '0.25rem 0.75rem',
          borderRadius: '20px',
        }}>
          {video.topic}
        </span>

        <h1 style={{
          fontSize: '1.8rem',
          fontWeight: 800,
          marginTop: '1rem',
          letterSpacing: '-0.5px',
        }}>
          {video.title}
        </h1>

        {/* Concepts list if extracted */}
        {video.concepts && video.concepts.length > 0 && (
          <div style={{ marginTop: '1.5rem' }}>
            <h3 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.75rem', fontWeight: 600 }}>
              Key Concepts ({video.concepts.length})
            </h3>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
              {video.concepts.map((c) => (
                <span key={c.id} style={{
                  fontSize: '0.8rem',
                  padding: '0.35rem 0.75rem',
                  borderRadius: '8px',
                  background: c.mastery_score > 0.7 ? 'var(--success-glow)' :
                             c.mastery_score > 0.3 ? 'rgba(253, 203, 110, 0.15)' :
                             'var(--bg-secondary)',
                  color: c.mastery_score > 0.7 ? 'var(--success)' :
                         c.mastery_score > 0.3 ? 'var(--warning)' :
                         'var(--text-secondary)',
                  border: '1px solid',
                  borderColor: c.mastery_score > 0.7 ? 'rgba(0, 206, 201, 0.3)' :
                               c.mastery_score > 0.3 ? 'rgba(253, 203, 110, 0.3)' :
                               'var(--border)',
                }}>
                  {c.name} {c.mastery_score > 0 && `(${Math.round(c.mastery_score * 100)}%)`}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Transcript */}
      <div style={{
        background: 'var(--bg-card)',
        borderRadius: '16px',
        border: '1px solid var(--border)',
        padding: '2rem',
        marginBottom: '1.5rem',
      }}>
        <h3 style={{
          fontSize: '0.9rem',
          fontWeight: 600,
          color: 'var(--text-secondary)',
          marginBottom: '1rem',
        }}>
          Video Transcript
        </h3>
        <div style={{
          fontSize: '0.9rem',
          lineHeight: 1.8,
          color: 'var(--text-primary)',
          maxHeight: '400px',
          overflowY: 'auto',
          whiteSpace: 'pre-wrap',
        }}>
          {video.transcript}
        </div>
      </div>

      {/* Action buttons */}
      <div style={{
        display: 'flex',
        gap: '1rem',
        justifyContent: 'center',
        flexWrap: 'wrap',
      }}>
        {!watched ? (
          <button
            onClick={handleWatch}
            style={{
              padding: '0.85rem 2rem',
              borderRadius: '12px',
              border: 'none',
              background: 'var(--gradient-1)',
              color: 'white',
              fontWeight: 700,
              fontSize: '1rem',
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            Mark as Watched
          </button>
        ) : (
          <button
            onClick={handleExtractAndStart}
            disabled={extracting || starting}
            style={{
              padding: '0.85rem 2rem',
              borderRadius: '12px',
              border: 'none',
              background: extracting || starting ? 'var(--border)' : 'var(--gradient-2)',
              color: extracting || starting ? 'var(--text-muted)' : '#0a0a0f',
              fontWeight: 700,
              fontSize: '1rem',
              cursor: extracting || starting ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s',
            }}
          >
            {extracting ? 'Analyzing concepts...' :
             starting ? 'Starting session...' :
             'Start Feynman Session'}
          </button>
        )}
      </div>

      {watched && !extracting && !starting && (
        <p style={{
          textAlign: 'center',
          marginTop: '1rem',
          fontSize: '0.85rem',
          color: 'var(--text-muted)',
        }}>
          Teach our AI intern what you just learned to solidify your understanding
        </p>
      )}
    </div>
  )
}
