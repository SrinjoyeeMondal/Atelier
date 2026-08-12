const BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  const payload = await response.json().catch(() => null)
  if (!response.ok) throw new Error(payload?.detail || `Request failed (${response.status})`)
  return payload
}

export const api = {
  createOutline: (body) => request('/api/generate/prompt', { method: 'POST', body: JSON.stringify(body) }),
  updateOutline: (id, body) => request(`/api/outline/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  generateContent: (id) => request(`/api/content/${id}/generate`, { method: 'POST' }),
  projectStatus: (id) => request(`/api/content/${id}/status`),
  projectContent: (id) => request(`/api/content/${id}`),
  updateBlock: (projectId, blockId, body) => request(`/api/blocks/${projectId}/blocks/${blockId}`, { method: 'PATCH', body: JSON.stringify(body) }),
  generateImage: (body) => request('/api/images/generate', { method: 'POST', body: JSON.stringify(body) }),
  exportProject: (id, format) => request(`/api/export/${id}/${format}`, { method: 'POST' }),
  exportUrl: (path) => `${BASE_URL}${path}`,
}
