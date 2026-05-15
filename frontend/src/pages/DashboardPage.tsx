import { useEffect, useState } from 'react'
import {
  fetchDependencyGraph,
  fetchHealth,
  fetchNamespaces,
  fetchPods,
} from '../services/clusterApi'

export function DashboardPage() {
  const [apiStatus, setApiStatus] = useState<string | null>(null)
  const [podCount, setPodCount] = useState<number | null>(null)
  const [nsCount, setNsCount] = useState<number | null>(null)
  const [graphCounts, setGraphCounts] = useState<{
    nodes: number
    edges: number
  } | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    async function load() {
      try {
        const [health, pods, namespaces, graph] = await Promise.all([
          fetchHealth(),
          fetchPods(),
          fetchNamespaces(),
          fetchDependencyGraph(),
        ])
        if (!active) return
        setApiStatus(health.status)
        setPodCount(pods.count)
        setNsCount(namespaces.count)
        setGraphCounts({ nodes: graph.nodes.length, edges: graph.edges.length })
        setError(null)
      } catch (err) {
        if (!active) return
        setError(err instanceof Error ? err.message : 'Request failed')
        setApiStatus(null)
        setPodCount(null)
        setNsCount(null)
        setGraphCounts(null)
      }
    }

    void load()
    return () => {
      active = false
    }
  }, [])

  return (
    <div className="max-w-xl space-y-4">
      <h1 className="text-lg font-semibold text-neutral-900">Dashboard</h1>

      {error ? (
        <p className="text-sm text-red-600">{error}</p>
      ) : (
        <p className="text-sm text-neutral-600">
          Data from the FastAPI backend. Configure{' '}
          <code className="rounded bg-neutral-100 px-1 text-neutral-800">
            VITE_API_BASE_URL
          </code>{' '}
          if needed.
        </p>
      )}

      <dl className="grid grid-cols-2 gap-x-4 gap-y-2 border border-neutral-200 p-3 text-sm">
        <dt className="text-neutral-600">API health</dt>
        <dd>{apiStatus ?? '—'}</dd>
        <dt className="text-neutral-600">Pods</dt>
        <dd>{podCount ?? '—'}</dd>
        <dt className="text-neutral-600">Namespaces</dt>
        <dd>{nsCount ?? '—'}</dd>
        <dt className="text-neutral-600">Graph nodes</dt>
        <dd>{graphCounts ? graphCounts.nodes : '—'}</dd>
        <dt className="text-neutral-600">Graph edges</dt>
        <dd>{graphCounts ? graphCounts.edges : '—'}</dd>
      </dl>
    </div>
  )
}
