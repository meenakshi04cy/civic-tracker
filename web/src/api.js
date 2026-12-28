const BASE = import.meta.env.VITE_API_URL ?? '/api'
let token = null

export async function api(path, options = {}) {
  const headers = { ...options.headers }
  if (token) headers.Authorization = `Bearer ${token}`
    const res = await fetch(`${BASE}${path}`, { ...options, headers })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const detail = typeof body.detail === 'string' ? body.detail : 'Check your input'
    throw new Error(detail)
  }
  return res.json()
}

const json = (data) => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(data),
})

export const register = (email, password) =>
  api('/auth/register', json({ email, password, is_adult: true, consent: true }))

export async function login(email, password) {
  const form = new URLSearchParams({ username: email, password })
  const data = await api('/auth/login', { method: 'POST', body: form })
  token = data.access_token
}

export const createIssue = (issue) => api('/issues', json(issue))

export function uploadPhoto(issueId, file) {
  const form = new FormData()
  form.append('file', file)
  return api(`/issues/${issueId}/photos`, { method: 'POST', body: form })
}