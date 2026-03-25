import { apiFetch } from './client'
import type { TriggersResponse } from '../types/api'

export const fetchTriggers = (timezone?: string, weekStart?: string) =>
  apiFetch<TriggersResponse>('/triggers', { timezone, week_start: weekStart })
