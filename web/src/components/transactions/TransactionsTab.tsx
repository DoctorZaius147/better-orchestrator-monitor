import { useState } from 'react'
import { createColumnHelper } from '@tanstack/react-table'
import { formatInTimeZone } from 'date-fns-tz'
import { useTransactions } from '../../hooks/useTransactions'
import { useConfig } from '../../context/ConfigContext'
import { DataTable } from '../shared/DataTable'
import { LoadingOverlay } from '../shared/LoadingOverlay'
import { ErrorBanner } from '../shared/ErrorBanner'
import { statusCellClass } from '../shared/StatusBadge'
import type { TransactionItem } from '../../types/api'

const col = createColumnHelper<TransactionItem>()

function fmtDate(iso: string | null, tz: string): string {
  if (!iso) return ''
  try {
    return formatInTimeZone(new Date(iso), tz, 'yyyy-MM-dd HH:mm:ss')
  } catch {
    return iso
  }
}

const STATUS_OPTIONS = ['All', 'Successful', 'Failed', 'InProgress', 'New']

export function TransactionsTab() {
  const { timezone, defaultFolderId } = useConfig()
  const [status, setStatus] = useState<string>('All')
  const [queueFilter, setQueueFilter] = useState<string>('All')
  const { data, isLoading, error } = useTransactions(
    status === 'All' ? null : status,
    defaultFolderId,
  )

  const allItems = data?.items ?? []
  const uniqueQueues = ['All', ...Array.from(new Set(allItems.map((i) => i.queue))).sort()]
  const items = queueFilter === 'All' ? allItems : allItems.filter((i) => i.queue === queueFilter)

  const columns = [
    col.accessor('queue', { header: 'Queue' }),
    col.accessor('reference', { header: 'Reference' }),
    col.accessor('status', { header: 'Status' }),
    col.accessor('priority', { header: 'Priority' }),
    col.accessor('creation_time', {
      header: 'Created',
      cell: (info) => fmtDate(info.getValue(), timezone),
    }),
    col.accessor('start_time', {
      header: 'Start',
      cell: (info) => fmtDate(info.getValue(), timezone),
    }),
    col.accessor('end_time', {
      header: 'End',
      cell: (info) => fmtDate(info.getValue(), timezone),
    }),
    col.accessor('folder', { header: 'Folder' }),
  ]

  const stats = data?.stats

  return (
    <div className="h-full flex flex-col gap-2 p-3 overflow-hidden">
      {/* Controls bar */}
      <div className="shrink-0 flex items-center justify-between flex-wrap gap-2">
        {stats ? (
          <p className="text-sm text-gray-600">
            <span className="text-green-700 font-semibold">Successful: {stats.Successful}</span>
            {' | '}
            <span className="text-red-700 font-semibold">Failed: {stats.Failed}</span>
            {' | '}
            <span className="text-blue-700 font-semibold">In Progress: {stats.InProgress}</span>
            {' | '}
            <span className="text-amber-600 font-semibold">New: {stats.New}</span>
          </p>
        ) : <span />}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">Status:</label>
            <select
              className="border border-gray-300 rounded px-2 py-1 text-sm"
              value={status}
              onChange={(e) => { setStatus(e.target.value); setQueueFilter('All') }}
            >
              {STATUS_OPTIONS.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">Queue:</label>
            <select
              className="border border-gray-300 rounded px-2 py-1 text-sm"
              value={queueFilter}
              onChange={(e) => setQueueFilter(e.target.value)}
            >
              {uniqueQueues.map((q) => <option key={q}>{q}</option>)}
            </select>
          </div>
          <span className="text-xs text-gray-400">{items.length} item(s)</span>
        </div>
      </div>

      {isLoading && <LoadingOverlay />}
      {error && <ErrorBanner message={(error as Error).message} />}

      {!isLoading && !error && (
        <div className="flex-1 min-h-0">
          <DataTable
            data={items}
            columns={columns}
            getCellClass={(row, colId) =>
              colId === 'status' ? statusCellClass(row.status) : ''
            }
          />
        </div>
      )}
    </div>
  )
}
