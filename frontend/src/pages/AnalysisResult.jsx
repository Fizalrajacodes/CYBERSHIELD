import React from 'react'

const AnalysisResult = () => {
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
      <main className="container" style={{ padding: '40px 24px', textAlign: 'center' }}>
        <h1 style={{ fontFamily: 'var(--font-heading)', fontSize: '36px', marginBottom: '16px' }}>Analysis Result</h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '16px' }}>Use the home page to run an analysis and see results here.</p>
      </main>
    </div>
  )
}

export default AnalysisResult
