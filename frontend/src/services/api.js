import axios from 'axios'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const getProducts = (params) => {
  return api.get('/products', { params })
}

export const getProduct = (id) => api.get(`/products/${id}`)
export const getRecommendations = (visitorId, limit = 10) =>
  api.get(`/recommendations/${visitorId}`, { params: { limit } })
export const getSimilarProducts = (productId, limit = 5) =>
  api.get(`/similar-products/${productId}`, { params: { limit } })
export const getSearchRecommendations = (query, limit = 12) =>
  api.get(`/recommendations/search`, { params: { query, limit } })
export const logSearch = (sessionId, query) =>
  api.post('/log-search', { session_id: sessionId, query })
export const getSessionRecommendations = (sessionId, limit = 12) =>
  api.get(`/recommendations/session/${sessionId}`, { params: { limit } })
export const logInteraction = (data) => api.post('/interactions', data)

export default api