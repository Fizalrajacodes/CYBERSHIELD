import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { requestPhoneVerification, verifyPhoneOtp, getUserByPhone } from '../services/api'
import './PhoneVerification.css'

const PhoneVerification = () => {
  const navigate = useNavigate()
  const [step, setStep] = useState('enter_phone')
  const [phone, setPhone] = useState('')
  const [otp, setOtp] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [smsSent, setSmsSent] = useState(false)
  const [userDetails, setUserDetails] = useState(null)
  const [showOtp, setShowOtp] = useState(false)

  const handleRequestOtp = async (e) => {
    e.preventDefault()
    setError('')
    if (!phone.trim()) {
      setError('Please enter a phone number')
      return
    }
    setLoading(true)
    try {
      const res = await requestPhoneVerification(phone)
      setSmsSent(true)
      setStep('enter_otp')
      setShowOtp(true)
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to send OTP. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleVerifyOtp = async (e) => {
    e.preventDefault()
    setError('')
    if (!otp.trim()) {
      setError('Please enter the OTP')
      return
    }
    setLoading(true)
    try {
      const res = await verifyPhoneOtp(phone, otp)
      setStep('user_details')
      await fetchUserDetails(res.phone)
    } catch (err) {
      setError(err.response?.data?.error || 'Verification failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fetchUserDetails = async (phoneNum) => {
    try {
      const res = await getUserByPhone(phoneNum)
      setUserDetails(res)
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to fetch user details.')
    }
  }

  const handleBack = () => {
    setStep('enter_phone')
    setOtp('')
    setShowOtp(false)
    setSmsSent(false)
    setError('')
  }

  return (
    <div className="phone-verify-page">
      <div className="phone-verify-bg">
        <div className="phone-verify-particles">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="phone-particle" />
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
              <li><a href="/dashboard">Dashboard</a></li>
            </ul>
          </nav>
        </div>
      </header>

      <main className="phone-verify-main">
        <div className="phone-verify-container">
          <div className="phone-verify-card">
            <div className="phone-verify-header">
              <div className="verify-step-indicator">
                <div className={`step-dot ${step === 'enter_phone' ? 'active' : step === 'enter_otp' || step === 'user_details' ? 'complete' : ''}`} />
                <div className="step-line" />
                <div className={`step-dot ${step === 'enter_otp' ? 'active' : step === 'user_details' ? 'complete' : ''}`} />
                <div className="step-line" />
                <div className={`step-dot ${step === 'user_details' ? 'active' : ''}`} />
              </div>
              <h2 className="phone-verify-title">
                {step === 'enter_phone' ? 'Verify Phone Number' : step === 'enter_otp' ? 'Enter OTP' : 'User Details'}
              </h2>
              <p className="phone-verify-subtitle">
                {step === 'enter_phone'
                  ? 'Enter your phone number to verify ownership and retrieve associated details'
                  : step === 'enter_otp'
                  ? 'Enter the 6-digit OTP sent to your number'
                  : 'Phone number verified successfully'}
              </p>
            </div>

            {error && (
              <div className="error-message">
                <span className="error-icon">⚠</span>
                {error}
              </div>
            )}

            {step === 'enter_phone' && (
              <form onSubmit={handleRequestOtp} className="phone-verify-form">
                <div className="form-group">
                  <label htmlFor="phone">Phone Number</label>
                  <div className="input-container">
                    <svg className="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 1.17 3.28 2 2 0 0 1-.54 2.56l-1 .8a2 2 0 0 1-2.5 0 19.83 19.83 0 0 1-1.56-1.87 2 2 0 0 1 0-2.13V5a2 2 0 0 1 1.72-2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 1.17 3.28 2 2 0 0 1-.54 2.56l-1 .8a2 2 0 0 1-2.5 0 19.83 19.83 0 0 1-1.56-1.87 2 2 0 0 1 0-2.13V5a2 2 0 0 1 1.72-2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 1.17 3.28 2 2 0 0 1-.54 2.56l-1 .8a2 2 0 0 1-2.5 0 19.83 19.83 0 0 1-1.56-1.87 2 2 0 0 1 0-2.13z" />
                    </svg>
                    <input
                      id="phone"
                      type="tel"
                      placeholder="+91 98765 43210"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                      required
                    />
                  </div>
                </div>

                <button type="submit" className="btn btn-primary btn-large phone-btn" disabled={loading}>
                  {loading ? (
                    <span className="btn-loading">
                      <span className="spinner"></span>
                      Sending OTP...
                    </span>
                  ) : 'Send OTP'}
                </button>
              </form>
            )}

            {step === 'enter_otp' && (
              <form onSubmit={handleVerifyOtp} className="phone-verify-form">
                <div className="form-group">
                  <label htmlFor="otp">OTP Code</label>
                  <div className="otp-container">
                    <input
                      id="otp"
                      type={showOtp ? "text" : "password"}
                      placeholder="Enter 6-digit OTP"
                      value={otp}
                      onChange={(e) => setOtp(e.target.value)}
                      maxLength={6}
                      required
                    />
                    <button
                      type="button"
                      className="otp-toggle-btn"
                      onClick={() => setShowOtp(!showOtp)}
                      title={showOtp ? "Hide OTP" : "Show OTP"}
                    >
                      {showOtp ? '👁️' : '🔒'}
                    </button>
                  </div>
                  {smsSent && (
                    <p className="otp-hint">Demo OTP will appear in the network response. Enter any 6-digit code.</p>
                  )}
                </div>

                <div className="phone-actions">
                  <button type="button" className="btn btn-secondary phone-back-btn" onClick={handleBack}>
                    ← Back
                  </button>
                  <button type="submit" className="btn btn-primary btn-large phone-btn" disabled={loading}>
                    {loading ? (
                      <span className="btn-loading">
                        <span className="spinner"></span>
                        Verifying...
                      </span>
                    ) : 'Verify OTP'}
                  </button>
                </div>
              </form>
            )}

            {step === 'user_details' && userDetails && (
              <div className="user-details-view">
                <div className="verify-success">
                  <div className="success-icon">✅</div>
                  <h3>Phone Verified Successfully</h3>
                </div>

                {userDetails.user ? (
                  <div className="user-info-card">
                    <div className="user-detail-row">
                      <span className="user-detail-label">User ID</span>
                      <span className="user-detail-value">{userDetails.user.user_id}</span>
                    </div>
                    <div className="user-detail-row">
                      <span className="user-detail-label">Username</span>
                      <span className="user-detail-value">{userDetails.user.username}</span>
                    </div>
                    <div className="user-detail-row">
                      <span className="user-detail-label">Email</span>
                      <span className="user-detail-value">{userDetails.user.email}</span>
                    </div>
                    <div className="user-detail-row">
                      <span className="user-detail-label">Role</span>
                      <span className="user-detail-value">
                        <span className={`badge badge-${userDetails.user.role === 'admin' ? 'critical' : 'medium'}`}>
                          {userDetails.user.role}
                        </span>
                      </span>
                    </div>
                    <div className="user-detail-row">
                      <span className="user-detail-label">Status</span>
                      <span className="user-detail-value" style={{ color: 'var(--accent-green)' }}>
                        {userDetails.user.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </div>
                  </div>
                ) : (
                  <div className="user-info-card">
                    <p style={{ color: 'var(--text-muted)', fontSize: '14px', textAlign: 'center' }}>
                      No registered user account associated with this phone number.
                    </p>
                  </div>
                )}

                {userDetails.location && (
                  <div className="user-info-card" style={{ marginTop: '16px' }}>
                    <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '12px', fontSize: '16px' }}>Location Info</h3>
                    <div className="user-detail-row">
                      <span className="user-detail-label">Region</span>
                      <span className="user-detail-value">{userDetails.location.region || 'N/A'}</span>
                    </div>
                    <div className="user-detail-row">
                      <span className="user-detail-label">State</span>
                      <span className="user-detail-value">{userDetails.location.state || 'N/A'}</span>
                    </div>
                    <div className="user-detail-row">
                      <span className="user-detail-label">Country</span>
                      <span className="user-detail-value">{userDetails.location.country || 'N/A'}</span>
                    </div>
                    {userDetails.location.latitude && (
                      <div className="user-detail-row">
                        <span className="user-detail-label">Coordinates</span>
                        <span className="user-detail-value">
                          {userDetails.location.latitude}, {userDetails.location.longitude}
                        </span>
                      </div>
                    )}
                    {userDetails.location.note && (
                      <div className="user-detail-row">
                        <span className="user-detail-label">Note</span>
                        <span className="user-detail-value" style={{ color: 'var(--text-muted)', fontSize: '12px' }}>
                          {userDetails.location.note}
                        </span>
                      </div>
                    )}
                  </div>
                )}

                <div className="phone-verify-footer">
                  <button className="btn btn-secondary" onClick={() => { setStep('enter_phone'); setPhone(''); setOtp(''); setUserDetails(null); setShowOtp(false); setSmsSent(false); }}>
                    Verify Another Number
                  </button>
                  <button className="btn btn-primary" onClick={() => navigate('/dashboard')}>
                    Go to Dashboard
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}

export default PhoneVerification
