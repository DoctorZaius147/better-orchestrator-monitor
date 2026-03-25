import { useQuery } from '@tanstack/react-query'
import { fetchConfig } from './api/config'
import { ConfigProvider } from './context/ConfigContext'
import { AppShell } from './components/layout/AppShell'

function AppInner() {
  const { data: config, isLoading, error } = useQuery({
    queryKey: ['config'],
    queryFn: fetchConfig,
    staleTime: Infinity,
  })

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center text-gray-500">
        Connecting to Orchestrator…
      </div>
    )
  }

  if (error || !config) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="rounded-lg bg-red-50 border border-red-200 p-6 max-w-md text-center">
          <p className="font-semibold text-red-700 mb-2">Cannot reach the API server</p>
          <p className="text-sm text-red-600">
            Make sure the backend is running:{' '}
            <code className="bg-red-100 px-1 rounded">uvicorn server.app:app --reload --port 8000</code>
          </p>
        </div>
      </div>
    )
  }

  return (
    <ConfigProvider
      timezone={config.timezone}
      refreshIntervalMs={config.refresh_interval_seconds * 1000}
      defaultFolderId={config.default_folder_id}
    >
      <AppShell />
    </ConfigProvider>
  )
}

export default function App() {
  return <AppInner />
}
