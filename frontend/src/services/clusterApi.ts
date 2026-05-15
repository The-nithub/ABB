/**
 * Typed wrappers around backend routes under /api.
 */

import { apiGet } from './http'

export type HealthResponse = {
  status: string
}

export type ListResponse<T> = {
  count: number
  items: T[]
}

export type GraphResponse = {
  nodes: { id: string; kind: string; name: string; namespace: string }[]
  edges: { source: string; target: string; relation: string }[]
}

export function fetchHealth() {
  return apiGet<HealthResponse>('/api/health')
}

export function fetchPods() {
  return apiGet<ListResponse<Record<string, unknown>>>('/api/pods')
}

export function fetchNamespaces() {
  return apiGet<ListResponse<Record<string, unknown>>>('/api/namespaces')
}

export function fetchDependencyGraph() {
  return apiGet<GraphResponse>('/api/dependencies')
}
