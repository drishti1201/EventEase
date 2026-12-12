import { errorMessage } from './rules'

export async function api(path, { method = 'GET', body } = {}) {
  const session = JSON.parse(localStorage.getItem('session') || 'null')
  const res = await fetch(`/api${path}`, {
    method,
    headers: { 'Content-Type': 'application/json', ...(session && { Authorization: `Bearer ${session.token}` }) },
    body: body && JSON.stringify(body),
  })
  if (res.status === 401 && session) {
    localStorage.removeItem('session')
    location.reload()
  }
  if (res.status === 204) return null
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(errorMessage(data.detail))
  return data
}
