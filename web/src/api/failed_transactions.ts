import { apiFetch } from './client'
import type { FailedTransaction } from '../types/api'

export const fetchFailedTransactions = (
  days = 7,
  folderId?: number | null,
) =>
  apiFetch<FailedTransaction[]>('/failed-transactions', {
    days,
    folder_id: folderId ?? undefined,
  })
