import React, { useState, useMemo } from 'react'
import {
  RefreshCw,
  Search,
  ChevronsLeft,
  ChevronLeft,
  ChevronRight,
  ChevronsRight,
  X,
  Table2,
} from 'lucide-react'
import { format, isValid, parseISO } from 'date-fns'
import type { QueryResult, UseCaseInfo } from '../api'

interface DataExplorerTableProps {
  selectedUseCase: UseCaseInfo | null
  data: QueryResult | null
  loading: boolean
  onRefresh: () => void
  connected: boolean
}

function formatVal(val: unknown): string {
  if (val === null || val === undefined) return '—'
  if (typeof val === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(val)) {
    const d = parseISO(val)
    if (isValid(d)) return format(d, 'MMM dd, yyyy HH:mm:ss')
  }
  if (typeof val === 'object') return JSON.stringify(val)
  return String(val)
}

export const DataExplorerTable: React.FC<DataExplorerTableProps> = ({
  selectedUseCase,
  data,
  loading,
  onRefresh,
  connected,
}) => {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const [selectedRowIdx, setSelectedRowIdx] = useState<number | null>(null)
  const pageSize = 15

  const filteredRows = useMemo(() => {
    const rows = data?.rows || []
    if (!search.trim()) return rows
    const q = search.toLowerCase()
    return rows.filter((r) =>
      Object.values(r).some((v) => String(v ?? '').toLowerCase().includes(q)),
    )
  }, [data?.rows, search])

  const totalPages = Math.max(1, Math.ceil(filteredRows.length / pageSize))
  const safePage = Math.min(page, totalPages)
  const pageRows = filteredRows.slice((safePage - 1) * pageSize, safePage * pageSize)
  const selectedRow =
    selectedRowIdx !== null && pageRows[selectedRowIdx] ? pageRows[selectedRowIdx] : null

  return (
    <div className="flex flex-col lg:flex-row gap-4">
      {/* Main Table Card */}
      <div
        className={`bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-sm overflow-hidden transition-all duration-300 ${
          selectedRow ? 'lg:w-2/3' : 'w-full'
        }`}
      >
        {/* Toolbar */}
        <div className="px-5 py-3.5 border-b border-zinc-200 dark:border-zinc-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Table2 className="w-4 h-4 text-blue-500" />
            <h3 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50">
              Live Table Preview:{' '}
              <span className="font-mono text-blue-600 dark:text-blue-400">
                {selectedUseCase?.primary_table || '—'}
              </span>
            </h3>
          </div>

          <div className="flex items-center gap-2">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-zinc-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value)
                  setPage(1)
                  setSelectedRowIdx(null)
                }}
                placeholder="Filter rows..."
                className="bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg pl-8 pr-3 py-1.5 text-xs text-zinc-900 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
              />
            </div>
            <button
              type="button"
              onClick={onRefresh}
              disabled={!connected || loading}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 text-xs font-medium text-zinc-700 dark:text-zinc-200 hover:bg-zinc-50 dark:hover:bg-zinc-800 disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
            </button>
          </div>
        </div>

        {/* Table Body */}
        {!data || data.rows.length === 0 ? (
          <div className="p-10 text-center text-xs text-zinc-500 dark:text-zinc-400">
            {connected
              ? 'Click "Create & Seed DB" or "Refresh" to view live records from AlloyDB.'
              : 'Connect to an AlloyDB cluster above to inspect live database rows.'}
          </div>
        ) : (
          <>
            <div className="overflow-x-auto max-h-[460px]">
              <table className="w-full text-left border-collapse">
                <thead className="sticky top-0 bg-zinc-100 dark:bg-zinc-900 z-10 text-[11px] uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
                  <tr>
                    {data.columns.map((col) => (
                      <th
                        key={col}
                        className="px-3.5 py-2.5 font-mono font-semibold border-b border-zinc-200 dark:border-zinc-800 whitespace-nowrap"
                      >
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="text-xs divide-y divide-zinc-100 dark:divide-zinc-800/80">
                  {pageRows.map((row, idx) => {
                    const isSel = selectedRowIdx === idx
                    return (
                      <tr
                        key={idx}
                        onClick={() => setSelectedRowIdx(isSel ? null : idx)}
                        className={`cursor-pointer transition-colors ${
                          isSel
                            ? 'bg-blue-50 dark:bg-blue-900/40 hover:bg-blue-100 dark:hover:bg-blue-900/60'
                            : 'hover:bg-zinc-100 dark:hover:bg-zinc-800/60'
                        }`}
                      >
                        {data.columns.map((col) => {
                          const text = formatVal(row[col])
                          return (
                            <td
                              key={col}
                              className="px-3.5 py-2.5 text-zinc-900 dark:text-zinc-200 max-w-[240px] truncate"
                              title={text}
                            >
                              {text}
                            </td>
                          )
                        })}
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>

            {/* Pagination Controls */}
            <div className="px-4 py-2.5 border-t border-zinc-200 dark:border-zinc-800 flex items-center justify-between text-xs text-zinc-500 dark:text-zinc-400">
              <span>
                Showing {pageRows.length} of {filteredRows.length} loaded rows (click any row to inspect)
              </span>
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => {
                    setPage(1)
                    setSelectedRowIdx(null)
                  }}
                  disabled={safePage === 1}
                  className="p-1.5 rounded-md hover:bg-zinc-100 dark:hover:bg-zinc-800 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  aria-label="First page"
                >
                  <ChevronsLeft className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setPage((p) => Math.max(1, p - 1))
                    setSelectedRowIdx(null)
                  }}
                  disabled={safePage === 1}
                  className="p-1.5 rounded-md hover:bg-zinc-100 dark:hover:bg-zinc-800 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  aria-label="Previous page"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <span className="px-2 font-mono text-zinc-700 dark:text-zinc-300">
                  {safePage} / {totalPages}
                </span>
                <button
                  type="button"
                  onClick={() => {
                    setPage((p) => Math.min(totalPages, p + 1))
                    setSelectedRowIdx(null)
                  }}
                  disabled={safePage === totalPages}
                  className="p-1.5 rounded-md hover:bg-zinc-100 dark:hover:bg-zinc-800 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  aria-label="Next page"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setPage(totalPages)
                    setSelectedRowIdx(null)
                  }}
                  disabled={safePage === totalPages}
                  className="p-1.5 rounded-md hover:bg-zinc-100 dark:hover:bg-zinc-800 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  aria-label="Last page"
                >
                  <ChevronsRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Slide-in Investigation / Details Side Panel */}
      {selectedRow && (
        <div className="lg:w-1/3 bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm transition-all duration-300 flex flex-col max-h-[560px]">
          <div className="flex items-center justify-between pb-3 border-b border-zinc-200 dark:border-zinc-800">
            <h4 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50">
              Record Details
            </h4>
            <button
              type="button"
              onClick={() => setSelectedRowIdx(null)}
              className="p-1 rounded-lg text-zinc-400 hover:text-zinc-700 dark:hover:text-zinc-200 hover:bg-zinc-100 dark:hover:bg-zinc-800"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="mt-3 space-y-2.5 overflow-y-auto pr-1">
            {Object.entries(selectedRow).map(([k, v]) => (
              <div
                key={k}
                className="bg-zinc-50 dark:bg-zinc-900 border border-zinc-200/80 dark:border-zinc-800 rounded-lg p-3"
              >
                <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
                  {k}
                </div>
                <div className="text-xs text-zinc-950 dark:text-zinc-100 mt-1 whitespace-pre-wrap break-words">
                  {formatVal(v)}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
