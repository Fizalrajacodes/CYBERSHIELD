import React from 'react'
import { Routes, Route } from 'react-router-dom'
import Home from './pages/Home'
import AnalysisResult from './pages/AnalysisResult'
import Dashboard from './pages/Dashboard'
import Demo from './pages/Demo'
import Admin from './pages/Admin'
import AdminLogin from './pages/AdminLogin'
import Login from './pages/Login'
import Profile from './pages/Profile'
import History from './pages/History'
import PhoneVerification from './pages/PhoneVerification'

function App() {
  return (
    <div className="app">
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/result" element={<AnalysisResult />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/demo" element={<Demo />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="/admin-login" element={<AdminLogin />} />
        <Route path="/login" element={<Login />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/history" element={<History />} />
        <Route path="/phone-verify" element={<PhoneVerification />} />
      </Routes>
    </div>
  )
}

export default App
