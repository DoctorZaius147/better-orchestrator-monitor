import { useRef, useEffect, useState, useMemo, useCallback } from 'react'
import { useTriggers } from '../../hooks/useTriggers'
import { useConfig } from '../../context/ConfigContext'
import { LoadingOverlay } from '../shared/LoadingOverlay'
import { ErrorBanner } from '../shared/ErrorBanner'
import type { TriggerEntry } from '../../types/api'

// ---------------------------------------------------------------------------
// Timezone list (mirrors server/routers/triggers.py _COMMON_TIMEZONES)
// ---------------------------------------------------------------------------
const COMMON_TIMEZONES = [
  'UTC',
  'America/New_York',
  'America/Chicago',
  'America/Los_Angeles',
  'America/Santiago',
  'America/Buenos_Aires',
  'America/Sao_Paulo',
  'Europe/London',
  'Europe/Paris',
  'Asia/Shanghai',
  'Asia/Tokyo',
]

// ---------------------------------------------------------------------------
// Date helpers
// ---------------------------------------------------------------------------
function getMonday(d: Date): Date {
  const date = new Date(d)
  const day = date.getDay()
  const diff = day === 0 ? -6 : 1 - day
  date.setDate(date.getDate() + diff)
  date.setHours(0, 0, 0, 0)
  return date
}

function addDays(d: Date, n: number): Date {
  const result = new Date(d)
  result.setDate(result.getDate() + n)
  return result
}

function toDateKey(d: Date): string {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${dd}`
}

function isToday(d: Date): boolean {
  const now = new Date()
  return (
    d.getFullYear() === now.getFullYear() &&
    d.getMonth() === now.getMonth() &&
    d.getDate() === now.getDate()
  )
}

// ---------------------------------------------------------------------------
// 30-minute slot helpers
// SLOT_HEIGHT must be fixed — the time line uses pixel math based on it.
// ---------------------------------------------------------------------------
const SLOTS = Array.from({ length: 48 }, (_, i) => i)
const SLOT_HEIGHT = 96 // px — doubled; fixed so the time line pixel math is exact
// Approximate px height of one EventCard (border + padding + one line of text)
const CARD_HEIGHT_PX = 22
const MAX_VISIBLE = Math.floor((SLOT_HEIGHT - 4) / CARD_HEIGHT_PX) // cards that fit before "X more"

function timeToSlot(timeStr: string): number {
  const [h, m] = timeStr.split(':').map(Number)
  return h * 2 + (m >= 30 ? 1 : 0)
}

function slotLabel(slot: number): string {
  const h = Math.floor(slot / 2)
  const m = slot % 2 === 0 ? '00' : '30'
  return `${String(h).padStart(2, '0')}:${m}`
}

function nowPixelOffset(): number {
  const now = new Date()
  return ((now.getHours() * 60 + now.getMinutes()) / 30) * SLOT_HEIGHT
}

// ---------------------------------------------------------------------------
// Event card — must truncate to prevent overflow into adjacent columns
// ---------------------------------------------------------------------------
function EventCard({ entry }: { entry: TriggerEntry }) {
  const enabled = entry.enabled
  return (
    <div
      className={`text-xs rounded border px-1 py-0.5 cursor-default leading-tight overflow-hidden whitespace-nowrap text-ellipsis ${
        enabled
          ? 'bg-green-100 border-green-400 text-green-900'
          : 'bg-gray-100 border-gray-300 text-gray-500'
      }`}
      title={`${entry.name}\n${entry.process}\n${entry.time}${entry.next_run ? `\nNext: ${entry.next_run}` : ''}`}
    >
      <span className="font-medium">{entry.name}</span>
      {entry.process && entry.process !== 'N/A' && (
        <span className="opacity-70"> · {entry.process}</span>
      )}
    </div>
  )
}

// ---------------------------------------------------------------------------
// Process multi-select dropdown
// ---------------------------------------------------------------------------
interface ProcessFilterProps {
  processes: string[]
  selected: Set<string>
  onChange: (next: Set<string>) => void
}

function ProcessFilter({ processes, selected, onChange }: ProcessFilterProps) {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)

  // Close when clicking outside
  useEffect(() => {
    if (!open) return
    function onDoc(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', onDoc)
    return () => document.removeEventListener('mousedown', onDoc)
  }, [open])

  const label = selected.size === 0 ? 'All Processes' : `Processes (${selected.size})`

  function toggle(p: string) {
    const next = new Set(selected)
    if (next.has(p)) next.delete(p)
    else next.add(p)
    onChange(next)
  }

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen((o) => !o)}
        className={`border rounded px-2 py-1 text-sm flex items-center gap-1 ${
          selected.size > 0
            ? 'border-blue-400 bg-blue-50 text-blue-700'
            : 'border-gray-300 hover:bg-gray-100 text-gray-600'
        }`}
      >
        {label}
        <span className="text-gray-400 text-xs">{open ? '▲' : '▼'}</span>
      </button>

      {open && (
        <div className="absolute top-full left-0 mt-1 bg-white border border-gray-200 rounded shadow-lg z-50 max-h-64 overflow-y-auto min-w-[220px]">
          <label className="flex items-center gap-2 px-3 py-1.5 hover:bg-gray-50 cursor-pointer border-b border-gray-100">
            <input
              type="checkbox"
              checked={selected.size === 0}
              onChange={() => onChange(new Set())}
            />
            <span className="text-sm text-gray-700">All</span>
          </label>
          {processes.map((p) => (
            <label key={p} className="flex items-center gap-2 px-3 py-1.5 hover:bg-gray-50 cursor-pointer">
              <input
                type="checkbox"
                checked={selected.has(p)}
                onChange={() => toggle(p)}
              />
              <span className="text-sm text-gray-700 truncate">{p}</span>
            </label>
          ))}
        </div>
      )}
    </div>
  )
}

// ---------------------------------------------------------------------------
// Main component
// ---------------------------------------------------------------------------
export function TriggersTab() {
  const { timezone } = useConfig()
  const [weekStart, setWeekStart] = useState<Date>(() => getMonday(new Date()))
  const [displayTz, setDisplayTz] = useState(timezone)
  const [enabledOnly, setEnabledOnly] = useState(false)
  const [selectedProcesses, setSelectedProcesses] = useState<Set<string>>(new Set())
  // Tracks which day+slot cells are expanded to show all entries beyond MAX_VISIBLE
  const [expandedCells, setExpandedCells] = useState<Set<string>>(new Set())

  function toggleExpand(cellKey: string) {
    setExpandedCells((prev) => {
      const next = new Set(prev)
      if (next.has(cellKey)) next.delete(cellKey)
      else next.add(cellKey)
      return next
    })
  }

  const { data, isLoading, error } = useTriggers(displayTz, toDateKey(weekStart))

  const byDate = data?.by_date ?? {}
  const availableTzs = data?.available_timezones ?? COMMON_TIMEZONES

  // Collect all unique process names across all dates
  const allProcesses = useMemo(() => {
    const set = new Set<string>()
    Object.values(byDate).forEach((entries) =>
      entries.forEach((e) => {
        if (e.process && e.process !== 'N/A') set.add(e.process)
      }),
    )
    return Array.from(set).sort()
  }, [byDate])

  // Week days: Mon … Sun
  const weekDays = Array.from({ length: 7 }, (_, i) => addDays(weekStart, i))

  const fmtDay = (d: Date) => d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  const weekLabel = `${fmtDay(weekDays[0])} – ${fmtDay(weekDays[6])}, ${weekDays[0].getFullYear()}`

  const goBack = () => setWeekStart((w) => addDays(w, -7))
  const goForward = () => setWeekStart((w) => addDays(w, 7))
  const goToday = () => setWeekStart(getMonday(new Date()))

  // Scroll to current time on load / week change
  const gridRef = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!gridRef.current) return
    const scrollTo = Math.max(0, nowPixelOffset() - SLOT_HEIGHT * 2)
    gridRef.current.scrollTop = scrollTo
  }, [weekStart])

  // Filter entries for a given day + slot
  const getSlotEntries = useCallback(
    (dayKey: string, slot: number): TriggerEntry[] => {
      const entries = byDate[dayKey] ?? []
      return entries.filter((e) => {
        if (enabledOnly && !e.enabled) return false
        if (selectedProcesses.size > 0 && !selectedProcesses.has(e.process)) return false
        return timeToSlot(e.time) === slot
      })
    },
    [byDate, enabledOnly, selectedProcesses],
  )

  // Count visible triggers for a day (header badge)
  const getDayCount = useCallback(
    (dayKey: string): number => {
      const entries = byDate[dayKey] ?? []
      return entries.filter((e) => {
        if (enabledOnly && !e.enabled) return false
        if (selectedProcesses.size > 0 && !selectedProcesses.has(e.process)) return false
        return true
      }).length
    },
    [byDate, enabledOnly, selectedProcesses],
  )

  const todayKey = toDateKey(new Date())
  const showTimeLine = weekDays.some((d) => isToday(d))
  const timeLineTop = nowPixelOffset()

  return (
    <div className="h-full flex flex-col gap-2 p-3 overflow-hidden">
      {/* Header controls */}
      <div className="shrink-0 flex items-center gap-3 flex-wrap">
        {/* Week navigation */}
        <button onClick={goBack} className="px-2 py-1 border border-gray-300 rounded text-sm hover:bg-gray-100">‹</button>
        <span className="font-semibold text-gray-700 text-sm min-w-[220px] text-center">{weekLabel}</span>
        <button onClick={goForward} className="px-2 py-1 border border-gray-300 rounded text-sm hover:bg-gray-100">›</button>
        <button onClick={goToday} className="px-3 py-1 border border-gray-300 rounded text-sm hover:bg-gray-100">Today</button>

        <div className="ml-auto flex items-center gap-3 flex-wrap">
          {/* Process multi-select */}
          <ProcessFilter
            processes={allProcesses}
            selected={selectedProcesses}
            onChange={setSelectedProcesses}
          />

          {/* Enabled-only toggle */}
          <label className="flex items-center gap-1.5 text-sm text-gray-600 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={enabledOnly}
              onChange={(e) => setEnabledOnly(e.target.checked)}
              className="rounded"
            />
            Enabled only
          </label>

          {/* Timezone selector */}
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">Timezone:</label>
            <select
              className="border border-gray-300 rounded px-2 py-1 text-sm"
              value={displayTz}
              onChange={(e) => setDisplayTz(e.target.value)}
            >
              {availableTzs.map((tz) => <option key={tz}>{tz}</option>)}
            </select>
          </div>
        </div>
      </div>

      {isLoading && <LoadingOverlay />}
      {error && <ErrorBanner message={(error as Error).message} />}

      {/* Weekly calendar grid */}
      {!isLoading && !error && (
        <div className="flex-1 min-h-0 flex flex-col overflow-hidden border border-gray-200 rounded-md bg-white">
          {/* Sticky day header */}
          <div className="shrink-0 grid grid-cols-[56px_repeat(7,1fr)] border-b border-gray-200 bg-gray-50">
            <div className="border-r border-gray-200" />
            {weekDays.map((d) => {
              const key = toDateKey(d)
              const todayCol = isToday(d)
              const count = getDayCount(key)
              return (
                <div
                  key={key}
                  className={`px-2 py-2 text-center border-r border-gray-200 last:border-r-0 ${todayCol ? 'bg-blue-50' : ''}`}
                >
                  <div className={`text-xs font-semibold ${todayCol ? 'text-blue-700' : 'text-gray-600'}`}>
                    {d.toLocaleDateString('en-US', { weekday: 'short' })}
                  </div>
                  <div className={`text-sm font-bold ${todayCol ? 'text-blue-700' : 'text-gray-800'}`}>
                    {d.getDate()}
                  </div>
                  {count > 0 && (
                    <div className="text-xs text-gray-400">{count} trigger{count !== 1 ? 's' : ''}</div>
                  )}
                </div>
              )
            })}
          </div>

          {/* Scrollable grid — all rows are fixed height so pixel math is exact */}
          <div ref={gridRef} className="flex-1 overflow-y-auto">
            {/* Relative wrapper so the time line can be absolutely positioned */}
            <div className="relative" style={{ height: SLOTS.length * SLOT_HEIGHT }}>

              {/* Current time line — only when today is in the visible week */}
              {showTimeLine && (
                <div
                  className="absolute left-14 right-0 z-20 pointer-events-none flex items-center"
                  style={{ top: timeLineTop }}
                >
                  <div className="w-2.5 h-2.5 rounded-full bg-red-500 -ml-1.5 shrink-0" />
                  <div className="flex-1 border-t-2 border-red-500" />
                </div>
              )}

              {/* Slot rows */}
              {SLOTS.map((slot) => (
                <div
                  key={slot}
                  className="absolute left-0 right-0 grid grid-cols-[56px_repeat(7,1fr)] border-b border-gray-100"
                  style={{ top: slot * SLOT_HEIGHT, height: SLOT_HEIGHT }}
                >
                  {/* Time label */}
                  <div className="text-[10px] text-gray-400 px-1 pt-1 border-r border-gray-200 select-none shrink-0">
                    {slot % 2 === 0 ? slotLabel(slot) : ''}
                  </div>

                  {/* Day cells — overflow-hidden prevents bleed into adjacent columns */}
                  {weekDays.map((d) => {
                    const key = toDateKey(d)
                    const entries = getSlotEntries(key, slot)
                    const todayCol = key === todayKey
                    const cellKey = `${key}-${slot}`
                    const isExpanded = expandedCells.has(cellKey)
                    const overflow = entries.length > MAX_VISIBLE
                    // When collapsed: show MAX_VISIBLE - 1 entries + the "X more" button
                    const visibleEntries =
                      overflow && !isExpanded ? entries.slice(0, MAX_VISIBLE - 1) : entries
                    const hiddenCount = entries.length - visibleEntries.length

                    return (
                      <div
                        key={key}
                        className={`border-r border-gray-100 last:border-r-0 px-0.5 py-0.5 flex flex-col gap-0.5 min-w-0 ${
                          todayCol ? 'bg-blue-50/20' : ''
                        } ${isExpanded ? '' : 'overflow-hidden'}`}
                        style={isExpanded ? { zIndex: 10, position: 'relative', background: 'white', boxShadow: '0 2px 8px rgba(0,0,0,0.12)' } : {}}
                      >
                        {visibleEntries.map((e, idx) => (
                          <EventCard key={`${e.schedule_id ?? e.name}-${idx}`} entry={e} />
                        ))}
                        {overflow && (
                          <button
                            onClick={() => toggleExpand(cellKey)}
                            className="text-[10px] text-blue-600 hover:text-blue-800 text-left px-1 leading-tight shrink-0"
                          >
                            {isExpanded ? '▲ show less' : `+${hiddenCount} more`}
                          </button>
                        )}
                      </div>
                    )
                  })}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
