import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { 
  getAdminDashboard, 
  getAdminAnalyses, 
  getAdminFeedback, 
  getAdminRiskDistribution,
  getAdminUsers,
  getAdminVerifications,
  getAdminLocations,
  getHealth 
} from '../services/api'
import './Tabs.css'

const Admin = () => {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [analyses, setAnalyses] = useState([])
  const [feedback, setFeedback] = useState([])
  const [users, setUsers] = useState([])
  const [verifications, setVerifications] = useState([])
  const [locations, setLocations] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')
  const [apiStatus, setApiStatus] = useState('checking')

  useEffect(() => {
    checkAuthAndApi()
  }, [])

  const checkAuthAndApi = async () => {
    const token = localStorage.getItem('cybershield_token')
    const userStr = localStorage.getItem('cybershield_user')
    
    if (!token || !userStr) {
      navigate('/admin-login')
      return
    }

    try {
      const user = JSON.parse(userStr)
      if (user.role !== 'admin') {
        navigate('/admin-login')
        return
      }
    } catch {
      navigate('/admin-login')
      return
    }

    try {
      const res = await getHealth()
      setApiStatus(res.status === 'healthy' ? 'healthy' : 'unhealthy')
    } catch {
      setApiStatus('unhealthy')
    }

    await loadAdminData()
  }

  const loadAdminData = async () => {
    setLoading(true)
    try {
      const [dashboardData, analysesData, feedbackData, usersData, verificationsData, locationsData] = await Promise.all([
        getAdminDashboard().catch(() => ({ stats: {} })),
        getAdminAnalyses().catch(() => ({ analyses: [] })),
        getAdminFeedback().catch(() => ({ feedback: [] })),
        getAdminUsers().catch(() => ({ users: [] })),
        getAdminVerifications().catch(() => ({ verifications: [] })),
        getAdminLocations().catch(() => ({ locations: [] }))
      ])
      
      setStats(dashboardData.stats || {})
      setAnalyses(analysesData.analyses || [])
      setFeedback(feedbackData.feedback || [])
      setUsers(usersData.users || [])
      setVerifications(verificationsData.verifications || [])
      setLocations(locationsData.locations || [])
    } catch {
      setStats({})
      setAnalyses([])
      setFeedback([])
      setUsers([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (activeTab === 'overview') {
      loadAdminData()
    }
  }, [activeTab])

  if (loading && activeTab === 'overview') {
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
          <p>Loading admin dashboard...</p>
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
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span className={`status-indicator ${apiStatus}`} />
            <nav>
              <ul className="nav-links">
                <li><a href="/">Home</a></li>
                <li><a href="/dashboard">User Dashboard</a></li>
              </ul>
            </nav>
          </div>
        </div>
      </header>
      <main className="container" style={{ padding: '40px 24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '36px', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h1 style={{ marginBottom: '4px', fontFamily: 'var(--font-heading)', fontSize: '36px' }}>Admin Dashboard</h1>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginTop: '6px', flexWrap: 'wrap' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', padding: '4px 14px', background: 'rgba(239, 68, 68, 0.12)', border: '1px solid rgba(239, 68, 68, 0.3)', borderRadius: '20px', fontSize: '13px', fontWeight: '600', color: '#fca5a5' }}>
                <span>🕵️</span>
                <span>Ethical Hacker &middot; Cybercrime Department</span>
              </span>
              <span style={{ color: 'var(--text-muted)', fontSize: '13px' }}>Privacy-by-design: user input content is not displayed here.</span>
            </div>
          </div>
            <div className="tabs">
            <button className={`tab ${activeTab === 'overview' ? 'active' : ''}`} onClick={() => setActiveTab('overview')}>Overview</button>
            <button className={`tab ${activeTab === 'analyses' ? 'active' : ''}`} onClick={() => setActiveTab('analyses')}>Analyses</button>
            <button className={`tab ${activeTab === 'phone' ? 'active' : ''}`} onClick={() => setActiveTab('phone')}>Phone Verifications</button>
            <button className={`tab ${activeTab === 'locations' ? 'active' : ''}`} onClick={() => setActiveTab('locations')}>Locations</button>
            <button className={`tab ${activeTab === 'feedback' ? 'active' : ''}`} onClick={() => setActiveTab('feedback')}>Feedback</button>
            <button className={`tab ${activeTab === 'users' ? 'active' : ''}`} onClick={() => setActiveTab('users')}>Users</button>
          </div>
        </div>

        {activeTab === 'overview' && (
          <div>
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
              <div className="stat-card">
                <div className="stat-value">{stats?.risk_distribution?.medium || 0}</div>
                <div className="stat-label">Medium</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{stats?.risk_distribution?.low || 0}</div>
                <div className="stat-label">Low</div>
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
                  <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>No analyses yet.</p>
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
          </div>
        )}

        {activeTab === 'analyses' && (
          <div className="card">
            <h3 className="card-title">Recent Analyses</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '20px' }}>Only metadata is shown. User input content is not included for privacy.</p>
            {analyses.length > 0 ? (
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
                    {analyses.map((a) => (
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
            ) : (
              <p style={{ color: 'var(--text-muted)' }}>No analyses recorded yet.</p>
            )}
          </div>
        )}

        {activeTab === 'feedback' && (
          <div className="card">
            <h3 className="card-title">User Feedback</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '20px' }}>Feedback is reviewed without exposing user-identifiable content.</p>
            {feedback.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {feedback.map((f, idx) => (
                  <div key={idx} style={{ padding: '14px', background: 'var(--bg-card)', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <span className={`badge badge-${f.feedback_type === 'positive' ? 'low' : 'medium'}`}>{f.feedback_type}</span>
                      <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{new Date(f.timestamp).toLocaleString()}</span>
                    </div>
                    <p style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>{f.comment}</p>
                    {f.analysis_id && <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>Analysis: {f.analysis_id}</p>}
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: 'var(--text-muted)' }}>No feedback recorded yet.</p>
            )}
          </div>
        )}

        {activeTab === 'users' && (
          <div className="card">
            <h3 className="card-title">Registered Users</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '20px' }}>User credentials are not displayed for privacy.</p>
            {users.length > 0 ? (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>User ID</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Username</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Email</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Role</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Status</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Created</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((u) => (
                      <tr key={u.user_id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                        <td style={{ padding: '12px 10px', fontFamily: 'var(--font-mono)', fontSize: '12px' }}>{u.user_id}</td>
                        <td style={{ padding: '12px 10px' }}>{u.username}</td>
                        <td style={{ padding: '12px 10px' }}>{u.email}</td>
                        <td style={{ padding: '12px 10px' }}>
                          <span className={`badge ${u.role === 'admin' ? 'badge-critical' : 'badge-medium'}`}>{u.role}</span>
                        </td>
                        <td style={{ padding: '12px 10px' }}>
                          <span className={`badge ${u.is_active ? 'badge-low' : 'badge-critical'}`}>{u.is_active ? 'Active' : 'Inactive'}</span>
                        </td>
                        <td style={{ padding: '12px 10px', color: 'var(--text-muted)' }}>{new Date(u.created_at).toLocaleDateString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
             ) : (
              <p style={{ color: 'var(--text-muted)' }}>No users registered yet.</p>
            )}
          </div>
        )}

        {activeTab === 'phone' && (
          <div className="card">
            <h3 className="card-title">Phone Verifications</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '20px' }}>Verified phone numbers with location data</p>
            {verifications.length > 0 ? (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Phone</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>User ID</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Verified At</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Region</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Country</th>
                    </tr>
                  </thead>
                  <tbody>
                    {verifications.map((v, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid var(--border-color)' }}>
                        <td style={{ padding: '12px 10px', fontFamily: 'var(--font-mono)', fontSize: '12px' }}>{v.phone}</td>
                        <td style={{ padding: '12px 10px' }}>{v.user_id || 'N/A'}</td>
                        <td style={{ padding: '12px 10px', color: 'var(--text-muted)' }}>{new Date(v.verified_at).toLocaleString()}</td>
                        <td style={{ padding: '12px 10px' }}>{v.location?.region || 'N/A'}</td>
                        <td style={{ padding: '12px 10px' }}>{v.location?.country || 'N/A'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p style={{ color: 'var(--text-muted)' }}>No phone verifications recorded yet.</p>
            )}
          </div>
        )}

        {activeTab === 'locations' && (
          <div className="card">
            <h3 className="card-title">User Locations</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '20px' }}>Location data derived from phone verification</p>
            {locations.length > 0 ? (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Phone</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>User ID</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Verified At</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Region</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>State</th>
                      <th style={{ padding: '14px 10px', color: 'var(--text-muted)', fontWeight: 500 }}>Coordinates</th>
                    </tr>
                  </thead>
                  <tbody>
                    {locations.map((loc, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid var(--border-color)' }}>
                        <td style={{ padding: '12px 10px', fontFamily: 'var(--font-mono)', fontSize: '12px' }}>{loc.phone}</td>
                        <td style={{ padding: '12px 10px' }}>{loc.user_id || 'N/A'}</td>
                        <td style={{ padding: '12px 10px', color: 'var(--text-muted)' }}>{new Date(loc.verified_at).toLocaleString()}</td>
                        <td style={{ padding: '12px 10px' }}>{loc.location?.region || 'N/A'}</td>
                        <td style={{ padding: '12px 10px' }}>{loc.location?.state || 'N/A'}</td>
                        <td style={{ padding: '12px 10px' }}>
                          {loc.location?.latitude && loc.location?.longitude
                            ? `${loc.location.latitude}, ${loc.location.longitude}`
                            : 'N/A'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p style={{ color: 'var(--text-muted)' }}>No location data available yet.</p>
            )}
          </div>
        )}

      </main>
    </div>
  )
}

export default Admin