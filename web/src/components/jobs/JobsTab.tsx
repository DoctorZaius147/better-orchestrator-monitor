import { createColumnHelper } from '@tanstack/react-table'
import { useJobs } from '../../hooks/useJobs'
import { useConfig } from '../../context/ConfigContext'
import { DataTable } from '../shared/DataTable'
import { LoadingOverlay } from '../shared/LoadingOverlay'
import { ErrorBanner } from '../shared/ErrorBanner'
import { statusCellClass } from '../shared/StatusBadge'
import type { Job } from '../../types/api'
import { formatInTimeZone } from 'date-fns-tz'

const col = createColumnHelper<Job>()

function fmtDuration(seconds: number | null): string {
  if (seconds === null) return 'N/A'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  return `${h}h ${m}m`
}

function fmtDate(iso: string | null, tz: string): string {
  if (!iso) return 'N/A'
  try {
    return formatInTimeZone(new Date(iso), tz, 'yyyy-MM-dd HH:mm:ss')
  } catch {
    return iso
  }
}

function makeColumns(tz: string) {
  return [
    col.accessor('process', { header: 'Process' }),
    col.accessor('robot', { header: 'Robot' }),
    col.accessor('machine', { header: 'Machine' }),
    col.accessor('hostname', { header: 'Hostname' }),
    col.accessor('state', { header: 'State' }),
    col.accessor('start_time', {
      header: 'Start Time',
      cell: (info) => fmtDate(info.getValue(), tz),
    }),
    col.accessor('duration_seconds', {
      header: 'Duration',
      cell: (info) => fmtDuration(info.getValue()),
    }),
    col.accessor('priority', { header: 'Priority' }),
  ]
}

function JobSection({
  title,
  jobs,
  tz,
}: {
  title: string
  jobs: Job[]
  tz: string
}) {
  return (
    <div className="flex-1 min-h-0 flex flex-col gap-1">
      <div className="shrink-0 flex items-center gap-2 px-1">
        <h2 className="font-semibold text-gray-700 text-sm">{title}</h2>
        <span className="text-xs text-gray-400">({jobs.length})</span>
      </div>
      <div className="flex-1 min-h-0">
        <DataTable
          data={jobs}
          columns={makeColumns(tz)}
          getCellClass={(row, colId) =>
            colId === 'state' ? statusCellClass(row.state) : ''
          }
        />
      </div>
    </div>
  )
}

export function JobsTab() {
  const { timezone, defaultFolderId } = useConfig()
  const { data, isLoading, error } = useJobs(defaultFolderId)

  if (isLoading) return <div className="h-full flex items-center justify-center"><LoadingOverlay /></div>
  if (error) return <div className="p-4"><ErrorBanner message={(error as Error).message} /></div>

  return (
    <div className="h-full flex flex-col gap-2 p-3 overflow-hidden">
      <JobSection title="Running Jobs" jobs={data?.running ?? []} tz={timezone} />
      <JobSection title="Pending Jobs" jobs={data?.pending ?? []} tz={timezone} />
      <JobSection title="Faulted Jobs (Last 7 Days)" jobs={data?.faulted ?? []} tz={timezone} />
    </div>
  )
}
