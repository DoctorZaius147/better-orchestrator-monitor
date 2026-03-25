import { apiFetch } from './client'
import type { JobsResponse } from '../types/api'

export const fetchJobs = (folderId?: number | null) =>
  apiFetch<JobsResponse>('/jobs', { folder_id: folderId ?? undefined })
