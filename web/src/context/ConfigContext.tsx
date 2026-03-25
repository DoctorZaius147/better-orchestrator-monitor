import React, { createContext, useContext, useState } from 'react'

interface ConfigCtx {
  timezone: string
  refreshIntervalMs: number
  autoRefresh: boolean
  defaultFolderId: number | null
  setAutoRefresh: (v: boolean) => void
}

const ConfigContext = createContext<ConfigCtx>({
  timezone: 'UTC',
  refreshIntervalMs: 120_000,
  autoRefresh: true,
  defaultFolderId: null,
  setAutoRefresh: () => undefined,
})

export function ConfigProvider({
  timezone,
  refreshIntervalMs,
  defaultFolderId,
  children,
}: {
  timezone: string
  refreshIntervalMs: number
  defaultFolderId: number | null
  children: React.ReactNode
}) {
  const [autoRefresh, setAutoRefresh] = useState(true)
  return (
    <ConfigContext.Provider
      value={{ timezone, refreshIntervalMs, autoRefresh, defaultFolderId, setAutoRefresh }}
    >
      {children}
    </ConfigContext.Provider>
  )
}

export const useConfig = () => useContext(ConfigContext)
