import { useQuery } from '@tanstack/react-query'
import { fetchFailedTransactions } from '../api/failed_transactions'
import { useConfig } from '../context/ConfigContext'

export function useFailedTransactions(days = 7, folderId?: number | null) {
  const { refreshIntervalMs, autoRefresh } = useConfig()
  return useQuery({
    queryKey: ['failed-transactions', days, folderId],
    queryFn: () => fetchFailedTransactions(days, folderId),
    refetchInterval: autoRefresh ? refreshIntervalMs : false,
    refetchIntervalInBackground: false,
  })
}
