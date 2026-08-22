import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getDashboard } from '../services/api'

const Dashboard = () => {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadDashboard()
  }, [])

  const loadDashboard = async () => {
    try {
      const data = await getDashboard()
      setStats(data)
    } catch {
      setStats({ total_analyses: 0, high_risk_detections: 0, categories: {}, recent_analyses: [], risk_distribution: {} })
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
          <p>Loading dashboard...</p>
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
              <li><a href="/demo">Demo</a></li>
              <li><a href="/history">History</a></li>
              <li><a href="/profile">Profile</a></li>
            </ul>
          </nav>
        </div>
      </header>
      <main className="container" style={{ padding: '40px 24px' }}>
        <h1 style={{ marginBottom: '32px', fontFamily: 'var(--font-heading)', fontSize: '36px' }}>Dashboard</h1>
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats?.total_analyses || 0}</div>
            <div className="stat-label">Total Analyses</div>
          </div>
          <div className="stat-card">
            <div className="stat-value risk-critical">{stats?.high_risk_detections || 0}</div>
            <div className="stat-label">High-Risk Detections</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats?.risk_distribution?.critical || 0}</div>
            <div className="stat-label">Critical</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats?.risk_distribution?.high || 0}</div>
            <div className="stat-label">High</div>
          </div>
        </div>
        <div className="dashboard-grid">
          <div className="card">
            <h3 className="card-title">Scam Categories</h3>
            {stats?.categories && Object.entries(stats.categories).length > 0 ? (
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {Object.entries(stats.categories).map(([cat, count]) => (
                  <li key={cat} style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 0', borderBottom: '1px solid var(--border-color)' }}>
                    <span style={{ textTransform: 'capitalize' }}>{cat.replace(/_/g, ' ')}</span>
                    <span style={{ fontWeight: 600 }}>{count}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>No analyses yet. Run some analyses to see statistics.</p>
            )}
          </div>
          <div className="card">
            <h3 className="card-title">Risk Distribution</h3>
            {stats?.risk_distribution ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                {Object.entries(stats.risk_distribution).map(([level, count]) => (
                  <div key={level}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px', fontSize: '14px' }}>
                      <span style={{ textTransform: 'capitalize' }}>{level}</span>
                      <span>{count}</span>
                    </div>
                    <div className="progress-bar">
                      <div className="progress-fill" style={{ width: `${stats.total_analyses ? (count / stats.total_analyses) * 100 : 0}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>No data available.</p>
            )}
          </div>
        </div>
        {stats?.recent_analyses && stats.recent_analyses.length > 0 && (
          <div className="card" style={{ marginTop: '28px' }}>
            <h3 className="card-title">Recent Analyses</h3>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                    <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>ID</th>
                    <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Category</th>
                    <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Risk</th>
                    <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Score</th>
                    <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {stats.recent_analyses.map((a) => (
                    <tr key={a.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                      <td style={{ padding: '12px 10px', fontFamily: 'var(--font-mono)', fontSize: '12px' }}>{a.id}</td>
                      <td style={{ padding: '12px 10px', textTransform: 'capitalize' }}>{a.category?.replace(/_/g, ' ')}</td>
                      <td style={{ padding: '12px 10px' }}>
                        <span className={`badge badge-${a.risk_level?.toLowerCase()}`}>{a.risk_level}</span>
                      </td>
                      <td style={{ padding: '12px 10px' }}>{a.risk_score}/100</td>
                      <td style={{ padding: '12px 10px', color: 'var(--text-muted)' }}>{new Date(a.timestamp).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default Dashboard
