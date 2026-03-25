import { useState } from 'react'
import { createColumnHelper } from '@tanstack/react-table'
import { formatDistanceToNow } from 'date-fns'
import { useMachines } from '../../hooks/useMachines'
import { DataTable } from '../shared/DataTable'
import { LoadingOverlay } from '../shared/LoadingOverlay'
import { ErrorBanner } from '../shared/ErrorBanner'
import { statusCellClass } from '../shared/StatusBadge'
import type { Machine } from '../../types/api'

const col = createColumnHelper<Machine>()

function fmtLastSeen(iso: string | null): string {
  if (!iso) return 'Never'
  try {
    return formatDistanceToNow(new Date(iso), { addSuffix: true })
  } catch {
    return iso
  }
}

const COLUMNS = [
  col.accessor('hostname', { header: 'Hostname' }),
  col.accessor('machine_template', { header: 'Template' }),
  col.accessor('status', { header: 'Status' }),
  col.accessor('is_licensed', {
    header: 'License',
    cell: (info) => (info.getValue() ? 'Licensed' : 'Unlicensed'),
  }),
  col.accessor('last_seen', {
    header: 'Last Seen',
    cell: (info) => fmtLastSeen(info.getValue()),
  }),
]

const STATUS_OPTIONS = ['All', 'Available', 'In Use', 'Not available', 'Disconnected']

export function MachinesTab() {
  const { data, isLoading, error } = useMachines()
  const [templateFilter, setTemplateFilter] = useState('All')
  const [statusFilter, setStatusFilter] = useState('All')

  const summary = data?.summary
  const allMachines = data?.machines ?? []

  const uniqueTemplates = [
    'All',
    ...Array.from(new Set(allMachines.map((m) => m.machine_template))).sort(),
  ]

  const machines = allMachines.filter((m) => {
    if (templateFilter !== 'All' && m.machine_template !== templateFilter) return false
    if (statusFilter !== 'All' && m.status !== statusFilter) return false
    return true
  })

  return (
    <div className="h-full flex flex-col gap-2 p-3 overflow-hidden">
      {/* Summary + filters */}
      <div className="shrink-0 flex items-center justify-between flex-wrap gap-2">
        {summary ? (
          <p className="text-sm text-gray-600">
            <span className="text-green-700 font-semibold">Available: {summary.Available}</span>
            {' | '}
            <span className="text-blue-700 font-semibold">In Use: {summary['In Use']}</span>
            {' | '}
            <span className="text-gray-500 font-semibold">Not available: {summary['Not available']}</span>
            {' | '}
            <span className="text-red-700 font-semibold">Disconnected: {summary.Disconnected}</span>
            <span className="ml-3 text-gray-400">({machines.length} of {allMachines.length} hosts)</span>
          </p>
        ) : <span />}

        <div className="flex items-center gap-3 flex-wrap">
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">Template:</label>
            <select
              className="border border-gray-300 rounded px-2 py-1 text-sm"
              value={templateFilter}
              onChange={(e) => setTemplateFilter(e.target.value)}
            >
              {uniqueTemplates.map((t) => <option key={t}>{t}</option>)}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">Status:</label>
            <select
              className="border border-gray-300 rounded px-2 py-1 text-sm"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              {STATUS_OPTIONS.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
        </div>
      </div>

      {isLoading && <LoadingOverlay />}
      {error && <ErrorBanner message={(error as Error).message} />}

      {!isLoading && !error && (
        <div className="flex-1 min-h-0">
          <DataTable
            data={machines}
            columns={COLUMNS}
            getCellClass={(row, colId) => {
              if (colId === 'status') return statusCellClass(row.status)
              if (colId === 'is_licensed') return row.is_licensed ? 'text-green-700 font-semibold' : 'text-red-600 font-semibold'
              return ''
            }}
          />
        </div>
      )}
    </div>
  )
}
