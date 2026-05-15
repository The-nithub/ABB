import type { ReactNode } from 'react'

type SidebarLayoutProps = {
  children: ReactNode
}

export function SidebarLayout({ children }: SidebarLayoutProps) {
  return (
    <div className="flex min-h-screen bg-white text-neutral-900">
      <aside className="w-52 shrink-0 border-r border-neutral-200 p-4">
        <div className="mb-4 text-sm font-medium text-neutral-800">Cluster</div>
        <nav className="text-sm">
          <span className="block rounded border border-neutral-200 bg-neutral-50 px-2 py-1 text-neutral-800">
            Dashboard
          </span>
        </nav>
      </aside>
      <main className="min-w-0 flex-1 p-6">{children}</main>
    </div>
  )
}
