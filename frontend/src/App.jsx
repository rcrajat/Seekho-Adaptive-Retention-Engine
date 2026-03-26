import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom'
import Home from './pages/Home'
import VideoWatch from './pages/VideoWatch'
import FeynmanChat from './pages/FeynmanChat'
import Dashboard from './pages/Dashboard'
import ReviewPage from './pages/ReviewPage'

function NavBar() {
  const location = useLocation()
  const isActive = (path) => location.pathname === path

  return (
    <nav style={{
      background: 'var(--bg-secondary)',
      borderBottom: '1px solid var(--border)',
      padding: '0 2rem',
      position: 'sticky',
      top: 0,
      zIndex: 100,
      backdropFilter: 'blur(10px)',
    }}>
      <div style={{
        maxWidth: '1200px',
        margin: '0 auto',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        height: '64px',
      }}>
        <Link to="/" style={{
          fontSize: '1.4rem',
          fontWeight: 800,
          background: 'var(--gradient-1)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          textDecoration: 'none',
          letterSpacing: '-0.5px',
        }}>
          Seekho
        </Link>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          {[
            { path: '/', label: 'Videos' },
            { path: '/dashboard', label: 'Dashboard' },
          ].map(({ path, label }) => (
            <Link key={path} to={path} style={{
              padding: '0.5rem 1rem',
              borderRadius: '8px',
              fontSize: '0.9rem',
              fontWeight: 500,
              color: isActive(path) ? 'var(--accent-light)' : 'var(--text-secondary)',
              background: isActive(path) ? 'var(--accent-glow)' : 'transparent',
              textDecoration: 'none',
              transition: 'all 0.2s',
            }}>
              {label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <NavBar />
      <main style={{ maxWidth: '1200px', margin: '0 auto', padding: '2rem' }}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/video/:id" element={<VideoWatch />} />
          <Route path="/feynman/:sessionId" element={<FeynmanChat />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/review/:interventionId" element={<ReviewPage />} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}
