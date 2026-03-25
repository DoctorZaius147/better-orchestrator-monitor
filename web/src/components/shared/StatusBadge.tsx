const STATUS_CLASSES: Record<string, string> = {
  // Job states
  Running: 'bg-green-800 text-white',
  Pending: 'bg-yellow-400 text-black',
  Faulted: 'bg-red-700 text-white',
  Successful: 'bg-green-700 text-white',
  // Transaction statuses
  Failed: 'bg-red-700 text-white',
  InProgress: 'bg-blue-700 text-white',
  New: 'bg-amber-400 text-white',
  Retried: 'bg-orange-200 text-orange-900',
  // Machine statuses
  Available: 'bg-green-200 text-green-900',
  'In Use': 'bg-blue-200 text-blue-900',
  'Not available': 'bg-gray-200 text-gray-600',
  Busy: 'bg-yellow-200 text-yellow-900',
  Disconnected: 'bg-red-200 text-red-900',
  Unresponsive: 'bg-gray-400 text-white',
  // Exception types
  ApplicationException: 'bg-red-700 text-white',
  BusinessException: 'bg-orange-200 text-orange-900',
}

export function StatusBadge({ status }: { status: string }) {
  const cls = STATUS_CLASSES[status] ?? 'bg-gray-200 text-gray-700'
  return (
    <span className={`inline-flex items-center rounded px-2 py-0.5 text-xs font-semibold ${cls}`}>
      {status}
    </span>
  )
}

/** Returns a Tailwind class string for a status value (for cell backgrounds). */
export function statusCellClass(status: string): string {
  return STATUS_CLASSES[status] ?? ''
}
