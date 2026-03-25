import { useState } from 'react'
import { createColumnHelper } from '@tanstack/react-table'
import { formatInTimeZone } from 'date-fns-tz'
import { JsonView, allExpanded, defaultStyles } from 'react-json-view-lite'
import 'react-json-view-lite/dist/index.css'
import { useFailedTransactions } from '../../hooks/useFailedTransactions'
import { useConfig } from '../../context/ConfigContext'
import { DataTable } from '../shared/DataTable'
import { LoadingOverlay } from '../shared/LoadingOverlay'
import { ErrorBanner } from '../shared/ErrorBanner'
import { statusCellClass } from '../shared/StatusBadge'
import type { FailedTransaction } from '../../types/api'

const col = createColumnHelper<FailedTransaction>()

function fmtDate(iso: string | null, tz: string): string {
  if (!iso) return ''
  try {
    return formatInTimeZone(new Date(iso), tz, 'yyyy-MM-dd HH:mm:ss')
  } catch {
    return iso
  }
}

export function FailedTransactionsTab() {
  const { timezone, defaultFolderId } = useConfig()
  const { data, isLoading, error } = useFailedTransactions(7, defaultFolderId)
  const [selected, setSelected] = useState<FailedTransaction | null>(null)
  const [queueFilter, setQueueFilter] = useState<string>('All')

  const allItems = data ?? []
  const uniqueQueues = ['All', ...Array.from(new Set(allItems.map((i) => i.queue))).sort()]
  const items = queueFilter === 'All' ? allItems : allItems.filter((i) => i.queue === queueFilter)

  const columns = [
    col.accessor('queue', { header: 'Queue' }),
    col.accessor('reference', { header: 'Reference' }),
    col.accessor('exception_type', { header: 'Exception Type' }),
    col.accessor('error_message', {
      header: 'Error Message',
      cell: (info) => {
        const v = info.getValue()
        return v.length > 100 ? v.slice(0, 100) + '…' : v
      },
    }),
    col.accessor('retry_count', { header: 'Retries' }),
    col.accessor('creation_time', {
      header: 'Created',
      cell: (info) => fmtDate(info.getValue(), timezone),
    }),
    col.accessor('folder', { header: 'Folder' }),
  ]

  return (
    <div className="h-full flex flex-col gap-2 p-3 overflow-hidden">
      <div className="shrink-0 flex items-center gap-4 flex-wrap">
        <h2 className="font-semibold text-gray-700 text-sm">Failed Transactions (Last 7 Days)</h2>
        <span className="text-xs text-gray-400">({items.length})</span>
        <div className="flex items-center gap-2 ml-auto">
          <label className="text-sm text-gray-600">Queue:</label>
          <select
            className="border border-gray-300 rounded px-2 py-1 text-sm"
            value={queueFilter}
            onChange={(e) => { setQueueFilter(e.target.value); setSelected(null) }}
          >
            {uniqueQueues.map((q) => <option key={q}>{q}</option>)}
          </select>
        </div>
      </div>

      {isLoading && <LoadingOverlay />}
      {error && <ErrorBanner message={(error as Error).message} />}

      {!isLoading && !error && (
        <div className="flex-1 min-h-0 flex gap-3 overflow-hidden">
          {/* Table — 70% */}
          <div className="flex-[7] min-w-0 min-h-0">
            <DataTable
              data={items}
              columns={columns}
              onRowClick={setSelected}
              getCellClass={(row, colId) =>
                colId === 'exception_type' ? statusCellClass(row.exception_type) : ''
              }
              getRowClass={(row) => (selected?.id === row.id ? '!bg-blue-100' : '')}
            />
          </div>

          {/* Detail panel — 30% */}
          <div className="flex-[3] min-w-0 overflow-auto border border-gray-200 rounded-md bg-white p-3 text-xs">
            {selected ? (
              <div className="space-y-3">
                <h3 className="font-semibold text-gray-700">Transaction Details</h3>
                <dl className="grid grid-cols-2 gap-x-3 gap-y-1 text-gray-600">
                  <dt className="font-medium">Queue</dt><dd>{selected.queue}</dd>
                  <dt className="font-medium">Reference</dt><dd>{selected.reference}</dd>
                  <dt className="font-medium">Status</dt><dd>{selected.details.status}</dd>
                  <dt className="font-medium">Priority</dt><dd>{selected.details.priority}</dd>
                  <dt className="font-medium">Retries</dt><dd>{selected.retry_count}</dd>
                  <dt className="font-medium">Created</dt><dd>{fmtDate(selected.creation_time, timezone)}</dd>
                  <dt className="font-medium">Start</dt><dd>{fmtDate(selected.details.start_processing, timezone)}</dd>
                  <dt className="font-medium">End</dt><dd>{fmtDate(selected.details.end_processing, timezone)}</dd>
                </dl>

                <h3 className="font-semibold text-gray-700 pt-1">Exception</h3>
                <dl className="grid grid-cols-2 gap-x-3 gap-y-1 text-gray-600">
                  <dt className="font-medium">Type</dt><dd>{selected.details.exception.type}</dd>
                  <dt className="font-medium col-span-1">Reason</dt>
                  <dd className="col-span-1 break-words">{selected.details.exception.reason}</dd>
                </dl>
                {selected.details.exception.details && (
                  <pre className="bg-gray-50 rounded p-2 text-xs overflow-auto whitespace-pre-wrap max-h-32">
                    {selected.details.exception.details}
                  </pre>
                )}

                {selected.details.specific_content && (
                  <>
                    <h3 className="font-semibold text-gray-700 pt-1">Input Data</h3>
                    <JsonView
                      data={selected.details.specific_content}
                      shouldExpandNode={allExpanded}
                      style={defaultStyles}
                    />
                  </>
                )}
                {selected.details.output && (
                  <>
                    <h3 className="font-semibold text-gray-700 pt-1">Output Data</h3>
                    <JsonView
                      data={selected.details.output}
                      shouldExpandNode={allExpanded}
                      style={defaultStyles}
                    />
                  </>
                )}
              </div>
            ) : (
              <p className="text-gray-400 mt-8 text-center">Select a row to view details</p>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
