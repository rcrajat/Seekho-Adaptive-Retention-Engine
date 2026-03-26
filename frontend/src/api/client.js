import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000, // Claude API calls can take a while
})

export const videosApi = {
  list: (learnerId = 1) => api.get(`/videos?learner_id=${learnerId}`),
  get: (id, learnerId = 1) => api.get(`/videos/${id}?learner_id=${learnerId}`),
  markWatched: (id, learnerId = 1) =>
    api.post(`/videos/${id}/watch`, { learner_id: learnerId, video_id: id }),
  extractConcepts: (id) => api.post(`/videos/${id}/extract-concepts`),
}

export const feynmanApi = {
  start: (videoId, learnerId = 1) =>
    api.post('/feynman/start', { video_id: videoId, learner_id: learnerId }),
  respond: (sessionId, message) =>
    api.post('/feynman/respond', { session_id: sessionId, learner_message: message }),
  listSessions: (learnerId = 1) => api.get(`/feynman/sessions/${learnerId}`),
  getSession: (sessionId) => api.get(`/feynman/session/${sessionId}`),
}

export const knowledgeApi = {
  getKnowledge: (learnerId = 1) => api.get(`/learner/${learnerId}/knowledge`),
  getDashboard: (learnerId = 1) => api.get(`/learner/${learnerId}/dashboard`),
  getRecommendations: (learnerId = 1) => api.get(`/learner/${learnerId}/recommendations`),
  getGlobalGraph: (learnerId = 1) => api.get(`/graph/global?learner_id=${learnerId}`),
  buildEdges: () => api.post('/graph/build-edges'),
}

export const reviewsApi = {
  getReviews: (learnerId = 1) => api.get(`/reviews/${learnerId}`),
  generateContent: (interventionId) => api.post(`/reviews/${interventionId}/generate`),
  getDetail: (interventionId) => api.get(`/reviews/${interventionId}/detail`),
  complete: (interventionId, learnerResponse) =>
    api.post(`/reviews/${interventionId}/complete`, { learner_response: learnerResponse }),
  generateAll: (learnerId = 1) => api.post(`/reviews/${learnerId}/generate-all`),
}

export default api
