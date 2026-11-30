import React from 'react'
import ReactECharts from 'echarts-for-react'
import { Database, Activity, Cpu, Layers, ArrowUpRight } from 'lucide-react'
import type { IngestionStatus, UseCaseInfo } from '../api'

interface LiveMetricsRowProps {
  selectedUseCase: UseCaseInfo | null
  ingestion: IngestionStatus
  aiExtVersion: string
  darkMode: boolean
}

export const LiveMetricsRow: React.FC<LiveMetricsRowProps> = ({
  selectedUseCase,
  ingestion,
  aiExtVersion,
  darkMode,
}) => {
  const history = ingestion.history || []
  const timestamps = history.map((h) => h.timestamp)
  const rates = history.map((h) => h.inserted)

  const chartOption = {
    color: ['#3b82f6', '#10b981'],
    tooltip: {
      trigger: 'axis',
      backgroundColor: darkMode ? 'rgba(12, 12, 15, 0.95)' : 'rgba(255, 255, 255, 0.95)',
      borderColor: darkMode ? '#27272a' : '#e4e4e7',
      textStyle: {
        color: darkMode ? '#fafafa' : '#09090b',
        fontFamily: 'DM Sans, sans-serif',
        fontSize: 12,
      },
    },
    grid: { top: 24, right: 20, bottom: 28, left: 48 },
    xAxis: {
      type: 'category',
      data: timestamps.length ? timestamps : ['Waiting...'],
      axisLine: { lineStyle: { color: darkMode ? '#27272a' : '#e4e4e7' } },
      axisLabel: { color: darkMode ? '#a1a1aa' : '#71717a', fontFamily: 'JetBrains Mono', fontSize: 11 },
    },
    yAxis: {
      type: 'value',
      name: 'Rows / Tick',
      nameTextStyle: { color: darkMode ? '#a1a1aa' : '#71717a', fontSize: 11 },
      splitLine: { lineStyle: { color: darkMode ? '#1e1e24' : '#f4f4f5' } },
      axisLabel: { color: darkMode ? '#a1a1aa' : '#71717a', fontFamily: 'JetBrains Mono', fontSize: 11 },
    },
    series: [
      {
        name: 'Inserted Rows',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: rates.length ? rates : [0],
        lineStyle: { width: 2.5, color: '#3b82f6' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(59, 130, 246, 0.28)' },
              { offset: 1, color: 'rgba(59, 130, 246, 0.01)' },
            ],
          },
        },
      },
    ],
  }

  return (
    <div className="space-y-4">
      {/* 4 KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs text-zinc-500 dark:text-zinc-400">
            <span>Active Database</span>
            <Database className="w-4 h-4 text-blue-500" />
          </div>
          <div className="mt-2 text-lg font-bold font-mono text-zinc-950 dark:text-zinc-50 truncate">
            {selectedUseCase?.db_name || '—'}
          </div>
          <div className="mt-1 flex items-center justify-between gap-2 text-xs text-zinc-500 dark:text-zinc-400">
            <span className="truncate">
              Table: <span className="font-mono">{selectedUseCase?.primary_table || '—'}</span>
            </span>
            {ingestion.db_size_pretty && (
              <span className="font-mono font-semibold px-2 py-0.5 rounded bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300 shrink-0">
                {ingestion.db_size_pretty}
              </span>
            )}
          </div>
        </div>

        <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs text-zinc-500 dark:text-zinc-400">
            <span>Total Records in DB</span>
            <Layers className="w-4 h-4 text-emerald-500" />
          </div>
          <div className="mt-2 flex items-baseline gap-2.5">
            <span className="text-2xl font-extrabold font-mono text-zinc-950 dark:text-zinc-50">
              {ingestion.total_rows_in_db.toLocaleString()}
            </span>
            {ingestion.session_inserted > 0 && (
              <span className="inline-flex items-center gap-0.5 text-xs font-medium px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400">
                <ArrowUpRight className="w-3 h-3" /> +{ingestion.session_inserted.toLocaleString()}
              </span>
            )}
          </div>
          <div className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">
            Inserted this session
          </div>
        </div>

        <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs text-zinc-500 dark:text-zinc-400">
            <span>Continuous Stream Rate</span>
            <Activity className="w-4 h-4 text-amber-500" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-extrabold font-mono text-zinc-950 dark:text-zinc-50">
              {ingestion.running ? `${ingestion.rows_per_sec}/s` : '0/s'}
            </span>
            <span
              className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                ingestion.running
                  ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400'
                  : 'bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400'
              }`}
            >
              {ingestion.running ? 'LIVE' : 'PAUSED'}
            </span>
          </div>
          <div className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">
            Adjustable real-time insert generator
          </div>
        </div>

        <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs text-zinc-500 dark:text-zinc-400">
            <span>AI Query Engine</span>
            <Cpu className="w-4 h-4 text-violet-500" />
          </div>
          <div className="mt-2 text-lg font-bold font-mono text-zinc-950 dark:text-zinc-50 truncate">
            {aiExtVersion ? `v${aiExtVersion}` : 'Ready to Inspect'}
          </div>
          <div className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">
            10 AI SQL functions • 4 subjects
          </div>
        </div>
      </div>

      {/* Live Throughput Chart (1 Chart Per Row, shown when history has data) */}
      {history.length > 0 && (
        <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h3 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50">
                Live Ingestion Throughput
              </h3>
              <p className="text-xs text-zinc-500 dark:text-zinc-400">
                Real-time rows inserted into <span className="font-mono">{ingestion.db_name}</span>
              </p>
            </div>
            <span className="text-xs font-mono text-zinc-500 dark:text-zinc-400">
              Last {history.length} intervals
            </span>
          </div>
          <ReactECharts option={chartOption} style={{ height: 180 }} notMerge />
        </div>
      )}
    </div>
  )
}
