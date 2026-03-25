export interface Config {
  timezone: string
  refresh_interval_seconds: number
  default_folder_id: number | null
}

export interface Folder {
  id: number
  display_name: string
  fully_qualified_name: string
}

export interface Job {
  id: number | null
  process: string
  robot: string
  machine: string
  hostname: string
  state: string
  start_time: string | null
  duration_seconds: number | null
  priority: string
}

export interface JobsResponse {
  running: Job[]
  pending: Job[]
  faulted: Job[]
}

export interface TransactionItem {
  id: number | null
  queue: string
  reference: string
  status: string
  priority: string
  creation_time: string | null
  start_time: string | null
  end_time: string | null
  folder: string
}

export interface TransactionStats {
  Successful: number
  Failed: number
  InProgress: number
  New: number
}

export interface TransactionsResponse {
  items: TransactionItem[]
  stats: TransactionStats
}

export interface ExceptionDetail {
  type: string
  reason: string
  details: string
}

export interface FailedTransactionDetails {
  status: string | null
  priority: string | null
  start_processing: string | null
  end_processing: string | null
  exception: ExceptionDetail
  specific_content: Record<string, unknown> | null
  output: Record<string, unknown> | null
}

export interface FailedTransaction {
  id: number | null
  queue: string
  reference: string
  exception_type: string
  error_message: string
  retry_count: number
  creation_time: string | null
  folder: string
  details: FailedTransactionDetails
}

export interface CalendarEntry {
  has_enabled: boolean
  count: number
}

export interface TriggerEntry {
  schedule_id: number | null
  name: string
  process: string
  enabled: boolean
  time: string
  next_run: string | null
}

export interface TriggersResponse {
  timezone: string
  available_timezones: string[]
  calendar: Record<string, CalendarEntry>
  by_date: Record<string, TriggerEntry[]>
}

export interface Machine {
  hostname: string
  machine_template: string
  status: string           // "Available" | "In Use" | "Not available" | "Disconnected"
  is_licensed: boolean
  last_seen: string | null // ISO timestamp
}

export interface MachinesSummary {
  Available: number
  'In Use': number
  'Not available': number
  Disconnected: number
}

export interface MachinesResponse {
  machines: Machine[]
  summary: MachinesSummary
}
