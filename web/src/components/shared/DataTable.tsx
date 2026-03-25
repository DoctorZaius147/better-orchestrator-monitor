import { useRef, useState } from 'react'
import {
  flexRender,
  getCoreRowModel,
  getSortedRowModel,
  useReactTable,
  type ColumnDef,
  type SortingState,
} from '@tanstack/react-table'
import { useVirtualizer } from '@tanstack/react-virtual'

interface DataTableProps<TRow> {
  data: TRow[]
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  columns: ColumnDef<TRow, any>[]
  getCellClass?: (row: TRow, columnId: string) => string
  getRowClass?: (row: TRow) => string
  onRowClick?: (row: TRow) => void
}

export function DataTable<TRow>({
  data,
  columns,
  getCellClass,
  getRowClass,
  onRowClick,
}: DataTableProps<TRow>) {
  const [sorting, setSorting] = useState<SortingState>([])

  const table = useReactTable({
    data,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  })

  const rows = table.getRowModel().rows
  const parentRef = useRef<HTMLDivElement>(null)

  const rowVirtualizer = useVirtualizer({
    count: rows.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 36,
    overscan: 10,
  })

  const virtualItems = rowVirtualizer.getVirtualItems()
  const totalSize = rowVirtualizer.getTotalSize()
  const paddingTop = virtualItems.length > 0 ? (virtualItems[0]?.start ?? 0) : 0
  const paddingBottom =
    virtualItems.length > 0
      ? totalSize - (virtualItems[virtualItems.length - 1]?.end ?? 0)
      : 0

  return (
    <div ref={parentRef} className="h-full overflow-auto border border-gray-200 rounded-md">
      <table className="w-full text-sm border-collapse">
        <thead className="sticky top-0 z-10 bg-gray-100 shadow-sm">
          {table.getHeaderGroups().map((hg) => (
            <tr key={hg.id}>
              {hg.headers.map((header) => (
                <th
                  key={header.id}
                  onClick={header.column.getToggleSortingHandler()}
                  className={`px-3 py-2 text-left font-semibold text-gray-600 border-b border-gray-200 whitespace-nowrap select-none ${
                    header.column.getCanSort() ? 'cursor-pointer hover:text-gray-900' : ''
                  }`}
                >
                  {header.isPlaceholder
                    ? null
                    : flexRender(header.column.columnDef.header, header.getContext())}
                  {header.column.getCanSort() && (
                    <span className="ml-1 text-gray-400 text-xs">
                      {{ asc: '▲', desc: '▼' }[header.column.getIsSorted() as string] ?? '⇅'}
                    </span>
                  )}
                </th>
              ))}
            </tr>
          ))}
        </thead>
        <tbody>
          {paddingTop > 0 && (
            <tr>
              <td colSpan={columns.length} style={{ height: paddingTop }} />
            </tr>
          )}
          {virtualItems.map((vi) => {
            const row = rows[vi.index]
            const rowClass = getRowClass ? getRowClass(row.original) : ''
            const isEven = vi.index % 2 === 0
            return (
              <tr
                key={row.id}
                onClick={() => onRowClick?.(row.original)}
                className={`border-b border-gray-100 transition-colors ${
                  isEven ? 'bg-white' : 'bg-gray-50'
                } hover:bg-blue-50 ${onRowClick ? 'cursor-pointer' : ''} ${rowClass}`}
              >
                {row.getVisibleCells().map((cell) => {
                  const cellClass = getCellClass
                    ? getCellClass(row.original, cell.column.id)
                    : ''
                  return (
                    <td
                      key={cell.id}
                      className={`px-3 py-1.5 text-left truncate max-w-xs ${cellClass}`}
                    >
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </td>
                  )
                })}
              </tr>
            )
          })}
          {paddingBottom > 0 && (
            <tr>
              <td colSpan={columns.length} style={{ height: paddingBottom }} />
            </tr>
          )}
        </tbody>
      </table>
      {rows.length === 0 && (
        <div className="py-10 text-center text-gray-400 text-sm">No data</div>
      )}
    </div>
  )
}
