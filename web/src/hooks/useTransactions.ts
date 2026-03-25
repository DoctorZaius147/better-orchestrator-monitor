import { useQuery } from '@tanstack/react-query'
import { fetchTransactions } from '../api/transactions'
import { useConfig } from '../context/ConfigContext'

export function useTransactions(status?: string | null, folderId?: number | null) {
  const { refreshIntervalMs, autoRefresh } = useConfig()
  return useQuery({
    queryKey: ['transactions', status, folderId],
    queryFn: () => fetchTransactions(status, folderId),
    refetchInterval: autoRefresh ? refreshIntervalMs : false,
    refetchIntervalInBackground: false,
  })
}
