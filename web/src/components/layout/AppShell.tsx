import { useState, useEffect } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { TabNav, type TabId } from './TabNav'
import { StatusBar } from './StatusBar'
import { JobsTab } from '../jobs/JobsTab'
import { TransactionsTab } from '../transactions/TransactionsTab'
import { TriggersTab } from '../triggers/TriggersTab'
import { FailedTransactionsTab } from '../failed-transactions/FailedTransactionsTab'
import { MachinesTab } from '../machines/MachinesTab'

export function AppShell() {
  const [activeTab, setActiveTab] = useState<TabId>('jobs')
  const queryClient = useQueryClient()

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === 'F5') {
        e.preventDefault()
        queryClient.invalidateQueries()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [queryClient])

  return (
    <div className="flex flex-col h-screen bg-gray-50 overflow-hidden">
      {/* Header */}
      <header className="shrink-0 flex items-center px-4 py-3 bg-[#1e3a5f] text-white shadow">
        <h1 className="text-lg font-bold tracking-wide">
          UiPath BOM{' '}
          <span className="text-sm font-normal opacity-70">— Better Orchestrator Monitor</span>
        </h1>
      </header>

      {/* Tab navigation */}
      <div className="shrink-0">
        <TabNav active={activeTab} onChange={setActiveTab} />
      </div>

      {/* Tab content — all mounted so TanStack Query cache persists on switch */}
      <main className="flex-1 min-h-0 overflow-hidden">
        <div className={`h-full ${activeTab === 'jobs' ? '' : 'hidden'}`}><JobsTab /></div>
        <div className={`h-full ${activeTab === 'transactions' ? '' : 'hidden'}`}><TransactionsTab /></div>
        <div className={`h-full ${activeTab === 'triggers' ? '' : 'hidden'}`}><TriggersTab /></div>
        <div className={`h-full ${activeTab === 'failed' ? '' : 'hidden'}`}><FailedTransactionsTab /></div>
        <div className={`h-full ${activeTab === 'machines' ? '' : 'hidden'}`}><MachinesTab /></div>
      </main>

      {/* Status bar */}
      <div className="shrink-0">
        <StatusBar />
      </div>
    </div>
  )
}
