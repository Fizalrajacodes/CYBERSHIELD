import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { getHealth, analyzeText, analyzeUrl, analyzeScreenshot, analyzeConversation, getDemoExamples, getDemoExample } from '../services/api'
import './Home.css'

const Home = () => {
  const navigate = useNavigate()
  const [apiStatus, setApiStatus] = useState('checking')
  const [activeModal, setActiveModal] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [headerScrolled, setHeaderScrolled] = useState(false)
  const scrollRef = useRef({})

  useEffect(() => {
    checkApi()
    initScrollReveal()
    const handleScroll = () => {
      setHeaderScrolled(window.scrollY > 50)
      revealOnScroll()
    }
    window.addEventListener('scroll', handleScroll, { passive: true })
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const checkApi = async () => {
    try {
      const res = await getHealth()
      setApiStatus(res.status === 'healthy' ? 'healthy' : 'unhealthy')
    } catch {
      setApiStatus('unhealthy')
    }
  }

  const initScrollReveal = () => {
    document.querySelectorAll('.scroll-reveal, .scroll-reveal-left, .scroll-reveal-right, .scroll-reveal-scale').forEach(el => {
      el.classList.add('waiting')
    })
    setTimeout(revealOnScroll, 100)
  }

  const revealOnScroll = () => {
    const elements = document.querySelectorAll('.scroll-reveal, .scroll-reveal-left, .scroll-reveal-right, .scroll-reveal-scale')
    elements.forEach(el => {
      const rect = el.getBoundingClientRect()
      const windowHeight = window.innerHeight
      if (rect.top < windowHeight * 0.85) {
        el.classList.add('revealed')
      }
    })
  }

  const handleAnalyze = async (type, data) => {
    setLoading(true)
    setResult(null)
    try {
      let res
      switch (type) {
        case 'text':
        case 'transcript':
          res = await analyzeText(data.text, data.language)
          break
        case 'url':
          res = await analyzeUrl(data.url)
          break
        case 'screenshot':
          if (data.file) {
            res = await analyzeScreenshot(data.file)
          } else {
            res = await analyzeText(data.text, data.language)
          }
          break
        case 'conversation':
          res = await analyzeConversation(data.messages, data.language)
          break
        default:
          res = await analyzeText(data.text, data.language)
      }
      setResult(res)
      setActiveModal('result')
    } catch (err) {
      setResult({ error: err.response?.data?.error || 'Analysis failed', verdict: 'ERROR' })
      setActiveModal('result')
    } finally {
      setLoading(false)
    }
  }

  const analysisTypes = [
    { id: 'text', icon: '💬', title: 'Check Message', desc: 'Analyse SMS, WhatsApp, or any text message', color: '#f59e0b' },
    { id: 'url', icon: '🔗', title: 'Check URL', desc: 'Verify suspicious links and websites', color: '#3b82f6' },
    { id: 'screenshot', icon: '📷', title: 'Analyse Screenshot', desc: 'Upload images of messages, emails, or pages', color: '#8b5cf6' },
    { id: 'conversation', icon: '🧾', title: 'Analyse Conversation', desc: 'Paste a full conversation to see attack progression', color: '#10b981' },
    { id: 'transcript', icon: '📞', title: 'Analyse Call Transcript', desc: 'Check call transcripts for scam patterns', color: '#ec4899' }
  ]

  return (
    <div className="home">
      {/* Floating particles */}
      <div className="particles">
        {Array.from({ length: 8 }).map((_, i) => (
          <div key={i} className="particle" />
        ))}
      </div>

      <header className={`header ${headerScrolled ? 'scrolled' : ''}`}>
        <div className="header-inner">
          <div className="logo">
            <div className="logo-icon">🛡️</div>
            <span className="logo-text">CyberShield</span>
          </div>
          <nav>
            <ul className="nav-links">
              <li><a href="#" onClick={() => setActiveModal(null)}>Home</a></li>
              <li><a href="/dashboard">Dashboard</a></li>
              <li><a href="/demo">Demo</a></li>
              <li><a href="/profile">Account</a></li>
              <li><a href="/login">Login</a></li>
            </ul>
          </nav>
        </div>
      </header>

      <main className="hero">
        <div className="container">
          {/* 3D Shield */}
          <div className="scroll-reveal-scale" style={{ marginBottom: '32px' }}>
            <div className="shield-3d">
              <div className="shield-3d-inner">
                <div className="shield-3d-front">🛡️</div>
                <div className="shield-3d-back">🛡️</div>
              </div>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px', marginBottom: '20px' }}>
            <span className={`status-indicator ${apiStatus}`} />
            <span style={{ fontSize: '13px', color: 'var(--text-muted)', fontWeight: 500 }}>
              {apiStatus === 'healthy' ? 'API Connected' : apiStatus === 'checking' ? 'Checking API...' : 'API Unavailable'}
            </span>
          </div>
          <h1 className="scroll-reveal">Detect the Scam.<br />Understand the Threat.</h1>
          <p className="hero-subtitle scroll-reveal delay-1">
            CyberShield is your AI-powered real-time scam protection assistant. 
            Analyse messages, URLs, screenshots, and conversations to stay safe.
          </p>
          <div className="card-grid">
            {analysisTypes.map((type, idx) => (
              <div
                key={type.id}
                className={`input-card scroll-reveal delay-${idx + 1}`}
                onClick={() => setActiveModal(type.id)}
                style={{ '--card-accent': type.color }}
              >
                <div className="input-card-icon">{type.icon}</div>
                <h3>{type.title}</h3>
                <p>{type.desc}</p>
              </div>
            ))}
          </div>

          {/* Stats section */}
          <div style={{ marginTop: '80px', marginBottom: '40px' }}>
            <div className="stats-grid">
              <div className="stat-card scroll-reveal delay-1">
                <div className="stat-value" style={{ color: 'var(--accent-gold)' }}>15+</div>
                <div className="stat-label">Scam Categories</div>
              </div>
              <div className="stat-card scroll-reveal delay-2">
                <div className="stat-value" style={{ color: 'var(--accent-green)' }}>95%</div>
                <div className="stat-label">Accuracy</div>
              </div>
              <div className="stat-card scroll-reveal delay-3">
                <div className="stat-value" style={{ color: 'var(--accent-blue)' }}>5000+</div>
                <div className="stat-label">Messages Analysed</div>
              </div>
              <div className="stat-card scroll-reveal delay-4">
                <div className="stat-value" style={{ color: 'var(--accent-purple)' }}>24/7</div>
                <div className="stat-label">Protection</div>
              </div>
            </div>
          </div>

          {/* Features section */}
          <div style={{ marginTop: '60px', textAlign: 'center' }}>
            <h2 className="scroll-reveal" style={{ fontFamily: 'var(--font-heading)', fontSize: '36px', marginBottom: '16px' }}>
              How It Works
            </h2>
            <p className="scroll-reveal delay-1" style={{ color: 'var(--text-muted)', marginBottom: '48px', maxWidth: '600px', margin: '0 auto 48px' }}>
              Our AI-powered engine uses advanced pattern recognition, URL analysis, and OCR to detect scams in real-time.
            </p>
            <div className="card-grid">
              <div className="card scroll-reveal-left delay-1">
                <div style={{ fontSize: '40px', marginBottom: '16px' }}>🔍</div>
                <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '8px' }}>Smart Detection</h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>ML-powered analysis with rule-based engine for maximum accuracy</p>
              </div>
              <div className="card scroll-reveal delay-2">
                <div style={{ fontSize: '40px', marginBottom: '16px' }}>🌐</div>
                <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '8px' }}>URL Scanner</h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>Advanced phishing detection with lookalike domain analysis</p>
              </div>
              <div className="card scroll-reveal-right delay-3">
                <div style={{ fontSize: '40px', marginBottom: '16px' }}>📸</div>
                <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '8px' }}>Image OCR</h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>Extract and analyse text from screenshots and images</p>
              </div>
            </div>
          </div>
        </div>
      </main>

      {activeModal && (
        <div className="modal-overlay" onClick={() => { setActiveModal(null); setResult(null); }}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={() => { setActiveModal(null); setResult(null); }}>×</button>
            <AnalysisModal
              type={activeModal}
              onAnalyze={handleAnalyze}
              loading={loading}
              result={result}
            />
          </div>
        </div>
      )}
    </div>
  )
}

const AnalysisModal = ({ type, onAnalyze, loading, result }) => {
  const [text, setText] = useState('')
  const [url, setUrl] = useState('')
  const [file, setFile] = useState(null)
  const [language, setLanguage] = useState('en')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (type === 'text' || type === 'transcript') {
      onAnalyze('text', { text, language })
    } else if (type === 'url') {
      onAnalyze('url', { url, language })
    } else if (type === 'screenshot') {
      onAnalyze('screenshot', { file, text, language })
    } else if (type === 'conversation') {
      const messages = text.split('\n').filter(Boolean).map((line, i) => ({
        id: i,
        text: line,
        sender: i % 2 === 0 ? 'them' : 'you'
      }))
      onAnalyze('conversation', { text, messages, language })
    }
  }

  const getTitle = () => {
    const titles = {
      text: 'Analyse Message',
      url: 'Check URL',
      screenshot: 'Analyse Screenshot',
      conversation: 'Analyse Conversation',
      transcript: 'Analyse Call Transcript'
    }
    return titles[type] || 'Analyse'
  }

  if (result) {
    return <ResultView result={result} />
  }

  return (
    <div className="analysis-modal">
      <h2 className="modal-title">{getTitle()}</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Language</label>
          <select value={language} onChange={(e) => setLanguage(e.target.value)}>
            <option value="en">English</option>
            <option value="ta">Tamil</option>
            <option value="tanglish">Tanglish</option>
          </select>
        </div>
        {(type === 'text' || type === 'transcript' || type === 'conversation') && (
          <div className="form-group">
            <label>{type === 'conversation' ? 'Paste conversation (one message per line)' : 'Paste the message or transcript'}</label>
            <textarea
              rows={8}
              placeholder={type === 'conversation' ? 'Them: Hello...\nYou: Hi...\nThem: Your account will be blocked...' : 'Paste the suspicious message here...'}
              value={text}
              onChange={(e) => setText(e.target.value)}
              required
            />
          </div>
        )}
        {type === 'url' && (
          <div className="form-group">
            <label>Enter suspicious URL</label>
            <input
              type="text"
              placeholder="https://example.com/login"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              required
            />
          </div>
        )}
        {type === 'screenshot' && (
          <div className="form-group">
            <label>Upload screenshot</label>
            <input
              type="file"
              accept="image/*"
              onChange={(e) => setFile(e.target.files[0])}
            />
            <div className="form-group" style={{ marginTop: '12px' }}>
              <label>Or paste text from the image</label>
              <textarea
                rows={4}
                placeholder="Paste text from the screenshot..."
                value={text}
                onChange={(e) => setText(e.target.value)}
              />
            </div>
          </div>
        )}
        <button type="submit" className="btn btn-primary btn-large" disabled={loading} style={{ width: '100%', marginTop: '16px' }}>
          {loading ? (
            <span style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <span className="spinner"></span>
              Analysing...
            </span>
          ) : '🔍 Analyse Now'}
        </button>
      </form>
    </div>
  )
}

const ResultView = ({ result }) => {
  const navigate = useNavigate()
  if (result.error) {
    return (
      <div className="result-modal">
        <h2>Analysis Error</h2>
        <p className="error-text">{result.error}</p>
        <button className="btn btn-secondary" onClick={() => navigate('/')}>Try Again</button>
      </div>
    )
  }
  const riskClass = `risk-${result.risk_level?.toLowerCase() || 'low'}`
  const badgeClass = `badge-${result.risk_level?.toLowerCase() || 'low'}`
  return (
    <div className="result-modal">
      <div className="result-header">
        <span className={`badge ${badgeClass}`}>{result.verdict?.replace(/_/g, ' ')}</span>
        <div className={`risk-score ${riskClass}`}>
          <span className="risk-number">{result.risk_score}/100</span>
          <span className="risk-label">{result.risk_level}</span>
        </div>
      </div>
      <div className="result-body">
        <div className="result-section">
          <h3>Possible Scam</h3>
          <p className="scam-category">{result.category?.replace(/_/g, ' ')}</p>
        </div>
        <div className="result-section">
          <h3>Confidence</h3>
          <p>{result.confidence}%</p>
        </div>
        {result.detected_indicators && result.detected_indicators.length > 0 && (
          <div className="result-section">
            <h3>Detected Indicators</h3>
            <ul className="indicator-list">
              {result.detected_indicators.map((ind, i) => <li key={i}>{ind}</li>)}
            </ul>
          </div>
        )}
        {result.social_engineering && Object.keys(result.social_engineering).length > 0 && (
          <div className="result-section">
            <h3>Social Engineering</h3>
            <div className="se-grid">
              {Object.entries(result.social_engineering).map(([key, val]) => (
                <div key={key} className="se-item">
                  <span className="se-label">{key.replace(/_/g, ' ')}</span>
                  <span className={`badge badge-${val.level?.toLowerCase()}`}>{val.level}</span>
                </div>
              ))}
            </div>
          </div>
        )}
        {result.safety_instructions && (
          <div className="result-section">
            <h3>What To Do Now</h3>
            <ul className="instruction-list">
              {result.safety_instructions.map((inst, i) => <li key={i}>{inst}</li>)}
            </ul>
          </div>
        )}
        {result.next_actions && (
          <div className="result-section">
            <h3>Recommended Next Actions</h3>
            <ul className="instruction-list">
              {result.next_actions.map((action, i) => <li key={i}>{action}</li>)}
            </ul>
          </div>
        )}
        {result.attack_chain && (
          <div className="result-section">
            <h3>Attack Chain</h3>
            {result.attack_chain.map((stage, i) => (
              <div key={i} className="chain-stage">
                <strong>Stage {stage.stage}:</strong> {stage.name}
                <span className="chain-indicators">{stage.indicators?.join(', ')}</span>
              </div>
            ))}
          </div>
        )}
        {result.signals && result.signals.length > 0 && (
          <div className="result-section">
            <h3>URL Signals</h3>
            <ul className="indicator-list">
              {result.signals.map((sig, i) => <li key={i}>{sig.signal}: {sig.description}</li>)}
            </ul>
          </div>
        )}
        {result.cybercrime_reporting && (
          <div className="result-section cybercrime-section">
            <h3>🚨 Report Cyber Crime</h3>
            <div className="cybercrime-card">
              <div className="cybercrime-helpline">
                <span className="helpline-icon">📞</span>
                <div>
                  <strong>{result.cybercrime_reporting.helpline.name}</strong>
                  <a href={`tel:${result.cybercrime_reporting.helpline.number}`} className="helpline-number">{result.cybercrime_reporting.helpline.number}</a>
                  <p>{result.cybercrime_reporting.helpline.description} — {result.cybercrime_reporting.helpline.available}</p>
                </div>
              </div>
              <div className="cybercrime-portal">
                <span className="portal-icon">🌐</span>
                <div>
                  <strong>{result.cybercrime_reporting.portal.name}</strong>
                <a href={result.cybercrime_reporting.portal.url} target="_blank" rel="noopener noreferrer" className="portal-link">{result.cybercrime_reporting.portal.url}</a>
                  <p>{result.cybercrime_reporting.portal.description}</p>
                </div>
              </div>
            </div>
            <div className="cybercrime-details">
              <h4>Email Contacts (State Cyber Cells)</h4>
              <div className="email-grid">
                {result.cybercrime_reporting.email_contacts.map((contact, i) => (
                  <a key={i} href={`mailto:${contact.email}`} className="email-item">
                    <span className="email-region">{contact.region}</span>
                    <span className="email-addr">{contact.email}</span>
                  </a>
                ))}
              </div>
            </div>
            <div className="cybercrime-details">
              <h4>Reporting Websites</h4>
              <div className="website-grid">
                {result.cybercrime_reporting.reporting_websites.map((site, i) => (
                  <a key={i} href={site.url} target="_blank" rel="noopener noreferrer" className="website-item">
                    <strong>{site.name}</strong>
                    <span className="website-url">{site.url}</span>
                    <span className="website-desc">{site.description}</span>
                  </a>
                ))}
              </div>
            </div>
            <div className="cybercrime-details">
              <h4>Report to Google</h4>
              <div className="website-grid">
                <a href={result.cybercrime_reporting.google_reporting.phishing_url} target="_blank" rel="noopener noreferrer" className="website-item">
                  <strong>Report Phishing to Google</strong>
                  <span className="website-url">{result.cybercrime_reporting.google_reporting.phishing_url}</span>
                </a>
                <a href={result.cybercrime_reporting.google_reporting.malware_url} target="_blank" rel="noopener noreferrer" className="website-item">
                  <strong>Report Malware to Google</strong>
                  <span className="website-url">{result.cybercrime_reporting.google_reporting.malware_url}</span>
                </a>
              </div>
              <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>{result.cybercrime_reporting.google_reporting.description}</p>
            </div>
            {result.cybercrime_reporting.report_this_url && (
              <div className="cybercrime-details">
                <h4>Report This URL</h4>
                <div className="website-grid">
                  <a href={result.cybercrime_reporting.report_this_url.google_phishing} target="_blank" rel="noopener noreferrer" className="website-item">
                    <strong>Report to Google Safe Browsing</strong>
                    <span className="website-url">Pre-filled with this URL</span>
                  </a>
                  <a href={result.cybercrime_reporting.report_this_url.url_void} target="_blank" rel="noopener noreferrer" className="website-item">
                    <strong>Scan on VirusTotal</strong>
                    <span className="website-url">Check URL reputation</span>
                  </a>
                  <a href={result.cybercrime_reporting.report_this_url.check_url} target="_blank" rel="noopener noreferrer" className="website-item">
                    <strong>Google Transparency Report</strong>
                    <span className="website-url">Check if flagged</span>
                  </a>
                </div>
              </div>
            )}
          </div>
        )}
        <p className="disclaimer">{result.disclaimer}</p>
      </div>
      <div className="result-actions">
        <button className="btn btn-primary" onClick={() => window.location.reload()}>Analyse Another</button>
        <button className="btn btn-secondary" onClick={() => navigate('/demo')}>Try Demo</button>
      </div>
    </div>
  )
}

export default Home
