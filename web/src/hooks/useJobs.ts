import { useQuery } from '@tanstack/react-query'
import { fetchJobs } from '../api/jobs'
import { useConfig } from '../context/ConfigContext'

export function useJobs(folderId?: number | null) {
  const { refreshIntervalMs, autoRefresh } = useConfig()
  return useQuery({
    queryKey: ['jobs', folderId],
    queryFn: () => fetchJobs(folderId),
    refetchInterval: autoRefresh ? refreshIntervalMs : false,
    refetchIntervalInBackground: false,
  })
}
