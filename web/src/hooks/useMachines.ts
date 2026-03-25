import { useQuery } from '@tanstack/react-query'
import { fetchMachines } from '../api/machines'
import { useConfig } from '../context/ConfigContext'

export function useMachines(folderId?: number | null) {
  const { refreshIntervalMs, autoRefresh } = useConfig()
  return useQuery({
    queryKey: ['machines', folderId],
    queryFn: () => fetchMachines(folderId),
    refetchInterval: autoRefresh ? refreshIntervalMs : false,
    refetchIntervalInBackground: false,
  })
}
