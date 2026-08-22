import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getDemoExamples, getDemoExample, analyzeText } from '../services/api'

const Demo = () => {
  const navigate = useNavigate()
  const [examples, setExamples] = useState([])
  const [loading, setLoading] = useState(true)
  const [result, setResult] = useState(null)
  const [analyzing, setAnalyzing] = useState(false)

  useEffect(() => {
    loadExamples()
  }, [])

  const loadExamples = async () => {
    try {
      const data = await getDemoExamples()
      setExamples(data.examples || [])
    } catch {
      setExamples([])
    } finally {
      setLoading(false)
    }
  }

  const tryExample = async (example) => {
    setAnalyzing(true)
    setResult(null)
    try {
      const data = await getDemoExample(example.id)
      const res = await analyzeText(data.text, data.language)
      setResult(res)
    } catch {
      setResult({ error: 'Demo analysis failed', verdict: 'ERROR' })
    } finally {
      setAnalyzing(false)
    }
  }

  if (result) {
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
              </ul>
            </nav>
          </div>
        </header>
        <main className="container" style={{ padding: '40px 24px' }}>
          <div className="modal-overlay" style={{ position: 'static', background: 'none', padding: 0 }} onClick={() => setResult(null)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '800px', margin: '0 auto' }}>
              <button className="modal-close" onClick={() => setResult(null)}>×</button>
              <ResultView result={result} onBack={() => setResult(null)} />
            </div>
          </div>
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
            </ul>
          </nav>
        </div>
      </header>
      <main className="container" style={{ padding: '40px 24px' }}>
        <h1 style={{ marginBottom: '8px', fontFamily: 'var(--font-heading)', fontSize: '36px' }}>Demo Mode</h1>
        <p style={{ color: 'var(--text-muted)', marginBottom: '36px', fontSize: '16px' }}>Click any example to see a complete analysis</p>
        {loading ? (
          <p>Loading examples...</p>
        ) : (
          <div className="card-grid">
            {examples.map((ex) => (
              <div key={ex.id} className="input-card" onClick={() => tryExample(ex)}>
                <div className="input-card-icon">🔍</div>
                <h3>{ex.title}</h3>
                <p>Language: {ex.language.toUpperCase()}</p>
                <p style={{ marginTop: '10px', fontSize: '13px', color: 'var(--accent-gold)', fontWeight: 500 }}>
                  {analyzing ? '🔄 Analysing...' : '[ Try Example ]'}
                </p>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}

const ResultView = ({ result, onBack }) => {
  if (result.error) {
    return (
      <div>
        <h2>Analysis Error</h2>
        <p className="error-text">{result.error}</p>
        <button className="btn btn-secondary" onClick={onBack}>Back to Demo</button>
      </div>
    )
  }
  const riskClass = `risk-${result.risk_level?.toLowerCase() || 'low'}`
  const badgeClass = `badge-${result.risk_level?.toLowerCase() || 'low'}`
  return (
    <div>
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
        <p className="disclaimer">{result.disclaimer}</p>
      </div>
      <div className="result-actions">
        <button className="btn btn-primary" onClick={onBack}>Try Another Example</button>
      </div>
    </div>
  )
}

export default Demo
