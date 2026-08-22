import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getCurrentUser, logout as apiLogout } from '../services/api'

const Profile = () => {
  const navigate = useNavigate()
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [loggingOut, setLoggingOut] = useState(false)

  useEffect(() => {
    const token = localStorage.getItem('cybershield_token')
    if (!token) {
      navigate('/login')
      return
    }
    loadUser()
  }, [navigate])

  const loadUser = async () => {
    try {
      const res = await getCurrentUser()
      setUser(res.user)
    } catch {
      localStorage.removeItem('cybershield_token')
      localStorage.removeItem('cybershield_user')
      navigate('/login')
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = async () => {
    setLoggingOut(true)
    try {
      await apiLogout()
    } catch {
      // Proceed with client-side logout even if API call fails
    } finally {
      localStorage.removeItem('cybershield_token')
      localStorage.removeItem('cybershield_user')
      navigate('/login')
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
          <p>Loading profile...</p>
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
              <li><a href="/phone-verify">Phone Verify</a></li>
              <li><a href="/profile">Profile</a></li>
            </ul>
          </nav>
        </div>
      </header>
      <main className="container" style={{ padding: '40px 24px' }}>
        <h1 style={{ marginBottom: '32px', fontFamily: 'var(--font-heading)' }}>My Profile</h1>
        <div className="profile-grid">
          <div className="card profile-card">
            <div className="profile-avatar">
              {user?.username?.charAt(0)?.toUpperCase() || 'U'}
            </div>
            <div className="profile-info">
              <h2>{user?.username}</h2>
              <p className="profile-email">{user?.email}</p>
              <span className={`badge badge-${user?.role === 'admin' ? 'critical' : 'medium'}`}>
                {user?.role}
              </span>
            </div>
          </div>
          <div className="card">
            <h3 className="card-title">Account Details</h3>
            <div className="detail-row">
              <span className="detail-label">User ID</span>
              <span className="detail-value" style={{ fontFamily: 'var(--font-mono)', fontSize: '13px' }}>{user?.user_id}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Email</span>
              <span className="detail-value">{user?.email}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Username</span>
              <span className="detail-value">{user?.username}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Role</span>
              <span className="detail-value">{user?.role}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Status</span>
              <span className="detail-value" style={{ color: 'var(--accent-green)' }}>Active</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Phone</span>
              <span className="detail-value">
                <button 
                  className="btn btn-secondary" 
                  onClick={() => navigate('/phone-verify')}
                  style={{ padding: '6px 16px', fontSize: '13px' }}
                >
                  Verify Phone Number
                </button>
              </span>
            </div>
          </div>
          <div className="card" style={{ marginTop: '24px' }}>
            <h3 className="card-title" style={{ marginBottom: '16px' }}>Session</h3>
            <button 
              className="btn btn-danger btn-large" 
              onClick={handleLogout} 
              disabled={loggingOut}
              style={{ width: '100%' }}
            >
              {loggingOut ? 'Logging out...' : 'Log Out'}
            </button>
          </div>
        </div>
      </main>
    </div>
  )
}

export default Profile
