import axios from 'axios'
import { useAuthStore } from '../store/auth'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API endpoints
export const agentsApi = {
  list: () => api.get('/agents'),
  get: (id: string) => api.get(`/agents/${id}`),
  create: (data: unknown) => api.post('/agents', data),
  update: (id: string, data: unknown) => api.patch(`/agents/${id}`, data),
  delete: (id: string) => api.delete(`/agents/${id}`),
  start: (id: string) => api.post(`/agents/${id}/start`),
  stop: (id: string) => api.post(`/agents/${id}/stop`),
  logs: (id: string) => api.get(`/agents/${id}/logs`),
}

export const strategiesApi = {
  get: (agentId: string) => api.get(`/strategies/${agentId}`),
  create: (data: unknown) => api.post('/strategies', data),
  update: (agentId: string, data: unknown) => api.put(`/strategies/${agentId}`, data),
  validate: (agentId: string) => api.post(`/strategies/${agentId}/validate`),
  getNodeTypes: () => api.get('/strategies/node-types'),
}

export const marketplaceApi = {
  list: (params?: Record<string, unknown>) => api.get('/marketplace', { params }),
  featured: () => api.get('/marketplace/featured'),
  get: (slug: string) => api.get(`/marketplace/${slug}`),
  create: (data: unknown) => api.post('/marketplace', data),
  deploy: (slug: string, agentName: string) => 
    api.post(`/marketplace/${slug}/deploy`, null, { params: { agent_name: agentName } }),
  reviews: (slug: string) => api.get(`/marketplace/${slug}/reviews`),
  createReview: (slug: string, data: unknown) => api.post(`/marketplace/${slug}/reviews`, data),
}

export const vibeApi = {
  generate: (prompt: string, context?: Record<string, unknown>) => 
    api.post('/vibe/generate', { prompt, context }),
  chat: (messages: Array<{ role: string; content: string }>, currentWorkflow?: unknown) =>
    api.post('/vibe/chat', { messages, current_workflow: currentWorkflow }),
  suggestImprovements: (workflow: unknown) =>
    api.post('/vibe/suggest-improvements', workflow),
  explainStrategy: (workflow: unknown) =>
    api.post('/vibe/explain-strategy', workflow),
  quickStartTemplates: () => api.get('/vibe/templates/quick-start'),
}

export const executionsApi = {
  trades: (params?: Record<string, unknown>) => api.get('/executions/trades', { params }),
  positions: (params?: Record<string, unknown>) => api.get('/executions/positions', { params }),
  performance: (agentId: string, period?: string) => 
    api.get(`/executions/performance/${agentId}`, { params: { period } }),
  equityCurve: (agentId: string, period?: string) =>
    api.get(`/executions/performance/${agentId}/equity-curve`, { params: { period } }),
  portfolio: () => api.get('/executions/portfolio'),
  analyticsSummary: (period?: string) => 
    api.get('/executions/analytics/summary', { params: { period } }),
}

