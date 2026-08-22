import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { login as apiLogin, register as apiRegister } from '../services/api'
import './Login.css'

const Login = () => {
  const navigate = useNavigate()
  const [isLogin, setIsLogin] = useState(true)
  const [formData, setFormData] = useState({ username: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 })

  useEffect(() => {
    const token = localStorage.getItem('cybershield_token')
    if (token) {
      navigate('/profile')
    }
  }, [navigate])

  useEffect(() => {
    const handleMouseMove = (e) => {
      setMousePos({ x: e.clientX / window.innerWidth, y: e.clientY / window.innerHeight })
    }
    window.addEventListener('mousemove', handleMouseMove)
    return () => window.removeEventListener('mousemove', handleMouseMove)
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      let res
      if (isLogin) {
        res = await apiLogin(formData.email, formData.password)
      } else {
        res = await apiRegister(formData.username, formData.email, formData.password)
      }
      localStorage.setItem('cybershield_token', res.token)
      localStorage.setItem('cybershield_user', JSON.stringify(res.user))
      navigate('/profile')
    } catch (err) {
      setError(err.response?.data?.error || 'Authentication failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-page">
      {/* Animated background */}
      <div className="login-bg">
        <div className="login-glow" style={{ transform: `translate(${mousePos.x * 20}px, ${mousePos.y * 20}px)` }} />
        <div className="login-glow-2" style={{ transform: `translate(${-mousePos.x * 15}px, ${-mousePos.y * 15}px)` }} />
        <div className="particles">
          {Array.from({ length: 12 }).map((_, i) => (
            <div key={i} className="particle" />
          ))}
        </div>
      </div>

      <header className="classical-header">
        <div className="header-inner">
          <div className="logo">
            <div className="logo-icon">🛡️</div>
            <span className="logo-text">CyberShield</span>
          </div>
          <nav>
            <ul className="nav-links">
              <li><a href="/">Home</a></li>
              <li><a href="/demo">Demo</a></li>
            </ul>
          </nav>
        </div>
      </header>

      <main className="login-main">
        <div className="login-container">
          {/* Left visual */}
          <div className="login-visual">
            <div className="visual-content">
              <div className="shield-3d">
                <div className="shield-3d-inner">
                  <div className="shield-3d-front">🛡️</div>
                  <div className="shield-3d-back">🛡️</div>
                </div>
              </div>
              <h1 className="visual-title">CyberShield</h1>
              <p className="visual-subtitle">Detect the Scam.<br />Understand the Threat.<br />Protect Yourself.</p>
              <div className="visual-divider">
                <span className="divider-dot"></span>
                <span className="divider-line"></span>
                <span className="divider-dot"></span>
              </div>
              <p className="visual-quote">"Vigilance is the price of safety in the digital age."</p>
            </div>
          </div>

          {/* Right form */}
          <div className="login-card-wrapper">
            <div className="login-card">
              <div className="card-ornament-top"></div>
              
              <div className="login-header">
                <h2 className="login-title">{isLogin ? 'Welcome Back' : 'Create Account'}</h2>
                <p className="login-subtitle">
                  {isLogin ? 'Sign in to access your dashboard' : 'Join CyberShield for enhanced protection'}
                </p>
              </div>

              {error && (
                <div className="error-message">
                  <span className="error-icon">⚠</span>
                  {error}
                </div>
              )}

              <form onSubmit={handleSubmit} className="login-form">
                {!isLogin && (
                  <div className="form-group">
                    <label htmlFor="username">Full Name</label>
                    <div className="input-container">
                      <svg className="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                        <circle cx="12" cy="7" r="4"/>
                      </svg>
                      <input
                        id="username"
                        type="text"
                        placeholder="Enter your full name"
                        value={formData.username}
                        onChange={(e) => setFormData({...formData, username: e.target.value})}
                        required
                      />
                    </div>
                  </div>
                )}

                <div className="form-group">
                  <label htmlFor="email">Email Address</label>
                  <div className="input-container">
                    <svg className="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                      <polyline points="22,6 12,13 2,6"/>
                    </svg>
                    <input
                      id="email"
                      type="email"
                      placeholder="you@example.com"
                      value={formData.email}
                      onChange={(e) => setFormData({...formData, email: e.target.value})}
                      required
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
                      placeholder="Enter your password"
                      value={formData.password}
                      onChange={(e) => setFormData({...formData, password: e.target.value})}
                      required
                      minLength={8}
                    />
                  </div>
                  <span className="input-hint">Minimum 8 characters</span>
                </div>

                <button type="submit" className="btn btn-primary btn-large login-btn" disabled={loading}>
                  {loading ? (
                    <span className="btn-loading">
                      <span className="spinner"></span>
                      Processing...
                    </span>
                  ) : isLogin ? 'Sign In' : 'Create Account'}
                </button>
              </form>

              <div className="login-footer">
                <div className="divider">
                  <span className="divider-text">or</span>
                </div>
                <p className="footer-text">
                  {isLogin ? "Don't have an account? " : "Already have an account? "}
                  <button className="link-btn" onClick={() => { setIsLogin(!isLogin); setError(''); }}>
                    {isLogin ? 'Create one' : 'Sign in'}
                  </button>
                </p>
              </div>

              <div className="card-ornament-bottom"></div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

export default Login
