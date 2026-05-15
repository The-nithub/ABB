/**
 * Low-level HTTP helpers for the FastAPI backend.
 * Base URL: VITE_API_BASE_URL or http://127.0.0.1:8000
 */

function apiBase(): string {
  const raw = import.meta.env.VITE_API_BASE_URL
  if (typeof raw === 'string' && raw.trim().length > 0) {
    return raw.replace(/\/$/, '')
  }
  return 'http://127.0.0.1:8000'
}

export async function apiGet<T>(path: string): Promise<T> {
  const normalized = path.startsWith('/') ? path : `/${path}`
  const res = await fetch(`${apiBase()}${normalized}`)
  if (!res.ok) {
    const body = await res.text()
    throw new Error(body || `${res.status} ${res.statusText}`)
  }
  return (await res.json()) as T
}
