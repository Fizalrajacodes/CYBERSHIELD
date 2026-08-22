import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cybershield_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('cybershield_token')
      localStorage.removeItem('cybershield_user')
    }
    return Promise.reject(error)
  }
)

export const analyzeText = async (text, language = 'en') => {
  const response = await api.post('/analyze/text', { text, language })
  return response.data
}

export const analyzeUrl = async (url) => {
  const response = await api.post('/analyze/url', { url })
  return response.data
}

export const analyzeScreenshot = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  const response = await api.post('/analyze/screenshot', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

export const analyzeConversation = async (messages, language = 'en') => {
  const response = await api.post('/analyze/conversation', { messages, language })
  return response.data
}

export const getAnalysis = async (id) => {
  const response = await api.get(`/analysis/${id}`)
  return response.data
}

export const submitFeedback = async (data) => {
  const response = await api.post('/feedback', data)
  return response.data
}

export const getDashboard = async () => {
  const response = await api.get('/dashboard')
  return response.data
}

export const getHealth = async () => {
  const response = await api.get('/health')
  return response.data
}

export const getDemoExamples = async () => {
  const response = await api.get('/demo/examples')
  return response.data
}

export const getDemoExample = async (id) => {
  const response = await api.get(`/demo/examples/${id}`)
  return response.data
}

export const login = async (email, password) => {
  const response = await api.post('/auth/login', { email, password })
  return response.data
}

export const register = async (username, email, password) => {
  const response = await api.post('/auth/register', { username, email, password })
  return response.data
}

export const logout = async () => {
  const response = await api.post('/auth/logout')
  return response.data
}

export const getCurrentUser = async () => {
  const response = await api.get('/auth/me')
  return response.data
}

export const getAdminDashboard = async () => {
  const response = await api.get('/admin/dashboard')
  return response.data
}

export const getAdminAnalyses = async (page = 1, limit = 50) => {
  const response = await api.get(`/admin/analyses?page=${page}&limit=${limit}`)
  return response.data
}

export const getAdminFeedback = async () => {
  const response = await api.get('/admin/feedback')
  return response.data
}

export const getAdminRiskDistribution = async () => {
  const response = await api.get('/admin/risk-distribution')
  return response.data
}

export const getAdminUsers = async () => {
  const response = await api.get('/admin/users')
  return response.data
}

export const adminLogin = async (username, password) => {
  const response = await api.post('/auth/admin-login', { username, password })
  return response.data
}

export const getUserAnalyses = async (userId) => {
  const response = await api.get(`/analysis/user/${userId}`)
  return response.data
}

export const requestPhoneVerification = async (phone) => {
  const response = await api.post('/auth/phone/request', { phone })
  return response.data
}

export const verifyPhoneOtp = async (phone, otp) => {
  const response = await api.post('/auth/phone/verify', { phone, otp })
  return response.data
}

export const getUserByPhone = async (phone) => {
  const response = await api.get(`/auth/user/${phone}`)
  return response.data
}

export const getPhoneVerificationHistory = async () => {
  const response = await api.get('/auth/phone/history')
  return response.data
}

export const getAdminVerifications = async () => {
  const response = await api.get('/admin/verifications')
  return response.data
}

export const getAdminVerificationByPhone = async (phone) => {
  const response = await api.get(`/admin/verification/${phone}`)
  return response.data
}

export const getAdminLocations = async () => {
  const response = await api.get('/admin/locations')
  return response.data
}

export default api
