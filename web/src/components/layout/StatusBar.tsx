import { useQueryClient } from '@tanstack/react-query'
import { useState, useEffect } from 'react'
import { useConfig } from '../../context/ConfigContext'

export function StatusBar() {
  const { autoRefresh, setAutoRefresh } = useConfig()
  const queryClient = useQueryClient()
  const [lastRefreshed, setLastRefreshed] = useState(new Date())

  useEffect(() => {
    const unsubscribe = queryClient.getQueryCache().subscribe((event) => {
      if (event.type === 'updated' && event.action.type === 'success') {
        setLastRefreshed(new Date())
      }
    })
    return unsubscribe
  }, [queryClient])

  function handleRefresh() {
    queryClient.invalidateQueries()
    setLastRefreshed(new Date())
  }

  const fmt = lastRefreshed.toLocaleTimeString()

  return (
    <footer className="flex items-center justify-between px-4 py-1.5 bg-white border-t border-gray-200 text-xs text-gray-500">
      <span>Last refreshed: {fmt}</span>
      <div className="flex items-center gap-3">
        <label className="flex items-center gap-1.5 cursor-pointer select-none">
          <input
            type="checkbox"
            className="accent-brand"
            checked={autoRefresh}
            onChange={(e) => setAutoRefresh(e.target.checked)}
          />
          Auto-refresh
        </label>
        <button
          onClick={handleRefresh}
          className="px-3 py-1 rounded bg-brand text-white hover:bg-brand-dark text-xs font-medium"
        >
          Refresh (F5)
        </button>
      </div>
    </footer>
  )
}
