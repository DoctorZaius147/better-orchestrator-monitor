import { useQuery } from '@tanstack/react-query'
import { fetchTriggers } from '../api/triggers'
import { useConfig } from '../context/ConfigContext'

export function useTriggers(timezone?: string, weekStart?: string) {
  // Triggers are expensive — refresh at 5× the base interval (min 5 min)
  const { refreshIntervalMs, autoRefresh } = useConfig()
  const triggerInterval = Math.max(refreshIntervalMs * 5, 300_000)
  return useQuery({
    queryKey: ['triggers', timezone, weekStart],
    queryFn: () => fetchTriggers(timezone, weekStart),
    refetchInterval: autoRefresh ? triggerInterval : false,
    refetchIntervalInBackground: false,
  })
}
