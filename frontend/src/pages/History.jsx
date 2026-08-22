import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getUserAnalyses, getCurrentUser } from '../services/api'

const History = () => {
  const navigate = useNavigate()
  const [analyses, setAnalyses] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('cybershield_token')
    if (!token) {
      navigate('/login')
      return
    }
    loadHistory()
  }, [navigate])

  const loadHistory = async () => {
    try {
      const userRes = await getCurrentUser()
      const userId = userRes.user.user_id
      const res = await getUserAnalyses(userId)
      setAnalyses(res.analyses || [])
    } catch {
      setAnalyses([])
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="dashboard">
        <header className="header">
          <div className="header-inner">
            <div className="logo">
              <div className="logo-icon">🛡️</div>
              <span className="logo-text">CyberShield</span>
            </div>
          </div>
        </header>
        <main className="container" style={{ padding: '60px 24px', textAlign: 'center' }}>
          <p>Loading history...</p>
        </main>
      </div>
    )
  }

  return (
    <div className="dashboard">
      <header className="header">
        <div className="header-inner">
          <div className="logo">
            <div className="logo-icon">🛡️</div>
            <span className="logo-text">CyberShield</span>
          </div>
          <nav>
            <ul className="nav-links">
              <li><a href="/">Home</a></li>
              <li><a href="/dashboard">Dashboard</a></li>
              <li><a href="/history">History</a></li>
              <li><a href="/profile">Profile</a></li>
            </ul>
          </nav>
        </div>
      </header>
      <main className="container" style={{ padding: '40px 24px' }}>
        <h1 style={{ marginBottom: '32px', fontFamily: 'var(--font-heading)' }}>Analysis History</h1>
        {analyses.length === 0 ? (
          <div className="card" style={{ textAlign: 'center', padding: '60px 24px' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '16px', marginBottom: '20px' }}>No analyses yet. Start your first analysis to see it here.</p>
            <a href="/" className="btn btn-primary">Start Analysis</a>
          </div>
        ) : (
          <div className="history-list">
            {analyses.map((analysis) => (
              <div key={analysis.id} className="history-item card">
                <div className="history-header">
                  <div>
                    <span className={`badge badge-${analysis.risk_level?.toLowerCase()}`}>{analysis.risk_level}</span>
                    <span className="history-category">{analysis.category?.replace(/_/g, ' ')}</span>
                  </div>
                  <span className="history-score">{analysis.risk_score}/100</span>
                </div>
                <div className="history-meta">
                  <span>{analysis.input_type}</span>
                  <span>{new Date(analysis.timestamp).toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}

export default History
