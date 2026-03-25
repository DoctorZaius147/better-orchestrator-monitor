import { apiFetch } from './client'
import type { MachinesResponse } from '../types/api'

export const fetchMachines = (folderId?: number | null) =>
  apiFetch<MachinesResponse>('/machines', { folder_id: folderId ?? undefined })
