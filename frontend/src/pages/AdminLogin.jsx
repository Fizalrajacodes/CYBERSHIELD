import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { adminLogin } from '../services/api'
import './AdminLogin.css'

const AdminLogin = () => {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const token = localStorage.getItem('cybershield_token')
    const userStr = localStorage.getItem('cybershield_user')
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr)
        if (user.role === 'admin') {
          navigate('/admin')
        }
      } catch {}
    }
  }, [navigate])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await adminLogin(formData.username, formData.password)
      localStorage.setItem('cybershield_token', res.token)
      localStorage.setItem('cybershield_user', JSON.stringify(res.user))
      navigate('/admin')
    } catch (err) {
      setError(err.response?.data?.error || 'Admin authentication failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="admin-login-page">
      <div className="admin-login-container">
        <div className="admin-login-card">
          <div className="admin-emblem">
            <div className="admin-emblem-ring"></div>
            <div className="admin-emblem-inner">🔐</div>
          </div>
          <h1 className="admin-login-title">Restricted Access</h1>
          <p className="admin-login-subtitle">Authorized Personnel Only</p>
          <div className="admin-role-badge">
            <span className="admin-role-icon">🕵️</span>
            <span>Ethical Hacker &middot; Cybercrime Department</span>
          </div>

          {error && (
            <div className="error-message">
              <span className="error-icon">⚠</span>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="admin-login-form">
            <div className="form-group">
              <label htmlFor="username">Admin Username</label>
              <div className="input-container">
                <svg className="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
                <input
                  id="username"
                  type="text"
                  placeholder="Enter admin username"
                  value={formData.username}
                  onChange={(e) => setFormData({...formData, username: e.target.value})}
                  required
                  autoComplete="username"
                />
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <div className="input-container">
                <svg className="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                  <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                </svg>
                <input
                  id="password"
                  type="password"
                  placeholder="Enter admin password"
                  value={formData.password}
                  onChange={(e) => setFormData({...formData, password: e.target.value})}
                  required
                  autoComplete="current-password"
                />
              </div>
            </div>

            <button type="submit" className="btn btn-primary btn-large admin-login-btn" disabled={loading}>
              {loading ? (
                <span className="btn-loading">
                  <span className="spinner"></span>
                  Authenticating...
                </span>
              ) : 'Authenticate'}
            </button>
          </form>

          <p className="admin-login-footer">
            This area is restricted to authorized personnel only.
          </p>
        </div>
      </div>
    </div>
  )
}

export default AdminLogin