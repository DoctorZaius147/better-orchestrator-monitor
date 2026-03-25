import { apiFetch } from './client'
import type { TransactionsResponse } from '../types/api'

export const fetchTransactions = (
  status?: string | null,
  folderId?: number | null,
) =>
  apiFetch<TransactionsResponse>('/transactions', {
    status: status ?? undefined,
    folder_id: folderId ?? undefined,
  })
