import React, { useState, useRef, useEffect } from 'react'
import {
  CloudSun,
  ShieldAlert,
  Gamepad2,
  Lock,
  ChevronDown,
  Database,
  Play,
  Square,
  Zap,
  Loader2,
  CheckCircle2,
  Sparkles,
} from 'lucide-react'
import type { UseCaseInfo, IngestionStatus } from '../api'

interface UseCaseControlPanelProps {
  useCases: UseCaseInfo[]
  selectedUseCase: UseCaseInfo | null
  onSelectUseCase: (uc: UseCaseInfo) => void
  connected: boolean
  provisioning: boolean
  provisionMessage: string | null
  onProvision: () => void
  ingestion: IngestionStatus
  rateSlider: number
  onRateSliderChange: (rate: number) => void
  onStartIngestion: () => void
  onStopIngestion: () => void
  onBurstInsert: (count: number) => void
  bursting: boolean
  insertSummary: string | null
}

function UseCaseIcon({ icon, className }: { icon: string; className?: string }) {
  switch (icon) {
    case 'cloud-sun':
      return <CloudSun className={className} />
    case 'shield-alert':
      return <ShieldAlert className={className} />
    case 'gamepad-2':
      return <Gamepad2 className={className} />
    case 'lock':
      return <Lock className={className} />
    default:
      return <Database className={className} />
  }
}

export const UseCaseControlPanel: React.FC<UseCaseControlPanelProps> = ({
  useCases,
  selectedUseCase,
  onSelectUseCase,
  connected,
  provisioning,
  provisionMessage,
  onProvision,
  ingestion,
  rateSlider,
  onRateSliderChange,
  onStartIngestion,
  onStopIngestion,
  onBurstInsert,
  bursting,
  insertSummary,
}) => {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const isRunningThisDb =
    ingestion.running && selectedUseCase && ingestion.use_case_id === selectedUseCase.id

  return (
    <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm transition-colors">
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
        {/* Left: Use Case Dropdown + Create DB */}
        <div className="xl:col-span-6 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50 tracking-tight">
              2. Demo Database & Use Case
            </h2>
            {selectedUseCase && (
              <span className="text-xs font-mono px-2 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-300">
                DB: {selectedUseCase.db_name}
              </span>
            )}
          </div>

          <div className="flex flex-col sm:flex-row gap-2.5">
            {/* Use Case Dropdown (relative z-30) */}
            <div className="relative z-30 flex-1" ref={ref}>
              <button
                type="button"
                onClick={() => setOpen((o) => !o)}
                className="w-full flex items-center justify-between gap-2.5 bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700 rounded-lg px-3.5 py-2.5 text-left transition-all"
              >
                {selectedUseCase ? (
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div
                      className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0"
                      style={{
                        backgroundColor: `${selectedUseCase.accent}1a`,
                        color: selectedUseCase.accent,
                      }}
                    >
                      <UseCaseIcon icon={selectedUseCase.icon} className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <div className="text-sm font-semibold text-zinc-950 dark:text-zinc-100 truncate">
                        {selectedUseCase.name}
                      </div>
                      <div className="text-xs font-mono text-zinc-500 dark:text-zinc-400 truncate">
                        {selectedUseCase.db_name}
                        {connected && (
                          <span
                            className={`ml-2 ${
                              selectedUseCase.exists_on_cluster
                                ? 'text-emerald-600 dark:text-emerald-400'
                                : 'text-amber-600 dark:text-amber-400'
                            }`}
                          >
                            • {selectedUseCase.exists_on_cluster ? 'Exists' : 'Will Create'}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                ) : (
                  <span className="text-sm text-zinc-500">Select a demo use case...</span>
                )}
                <ChevronDown
                  className={`w-4 h-4 text-zinc-400 shrink-0 transition-transform ${
                    open ? 'rotate-180' : ''
                  }`}
                />
              </button>

              {open && (
                <div className="absolute left-0 right-0 mt-1.5 bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-xl py-1.5 z-50">
                  {useCases.map((uc) => {
                    const active = selectedUseCase?.id === uc.id
                    return (
                      <button
                        key={uc.id}
                        type="button"
                        onClick={() => {
                          onSelectUseCase(uc)
                          setOpen(false)
                        }}
                        className={`w-full px-3.5 py-2.5 text-left flex items-start gap-3 transition-colors ${
                          active
                            ? 'bg-blue-50 dark:bg-blue-950/50'
                            : 'hover:bg-zinc-50 dark:hover:bg-zinc-800/70'
                        }`}
                      >
                        <div
                          className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0 mt-0.5"
                          style={{ backgroundColor: `${uc.accent}1a`, color: uc.accent }}
                        >
                          <UseCaseIcon icon={uc.icon} className="w-4 h-4" />
                        </div>
                        <div className="min-w-0 flex-1">
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-sm font-semibold text-zinc-950 dark:text-zinc-100">
                              {uc.name}
                            </span>
                            {connected && (
                              <span
                                className={`text-[11px] font-medium px-2 py-0.5 rounded-full ${
                                  uc.exists_on_cluster
                                    ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400'
                                    : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
                                }`}
                              >
                                {uc.exists_on_cluster ? 'Ready' : 'New DB'}
                              </span>
                            )}
                          </div>
                          <div className="text-xs font-mono text-zinc-500 dark:text-zinc-400">
                            {uc.db_name}
                          </div>
                          <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5 line-clamp-1">
                            {uc.description}
                          </p>
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            {/* Create / Initialize DB Button */}
            <button
              type="button"
              onClick={onProvision}
              disabled={!connected || !selectedUseCase || provisioning}
              className="inline-flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium text-sm px-4 py-2.5 rounded-lg shadow-sm transition-colors shrink-0"
            >
              {provisioning ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" /> Preparing DB...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  {selectedUseCase?.exists_on_cluster ? 'Load & Verify DB' : 'Create & Seed DB'}
                </>
              )}
            </button>
          </div>

          {selectedUseCase && (
            <p className="text-xs text-zinc-500 dark:text-zinc-400">
              {selectedUseCase.description}
            </p>
          )}

          {provisionMessage && (
            <div className="bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-200 dark:border-emerald-800/30 text-emerald-800 dark:text-emerald-300 rounded-lg px-3 py-2 text-xs flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{provisionMessage}</span>
            </div>
          )}
        </div>

        {/* Right: Continuous Insert Volume Controls */}
        <div className="xl:col-span-6 xl:border-l xl:border-zinc-100 xl:dark:border-zinc-800/80 xl:pl-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50 tracking-tight">
              3. Continuous Data Stream (Live Inserts)
            </h2>
            <span
              className={`inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-0.5 rounded-full ${
                isRunningThisDb
                  ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400'
                  : 'bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400'
              }`}
            >
              <span
                className={`w-1.5 h-1.5 rounded-full ${
                  isRunningThisDb ? 'bg-emerald-500 animate-pulse' : 'bg-zinc-400'
                }`}
              />
              {isRunningThisDb ? `Streaming ${ingestion.rows_per_sec} rows/s` : 'Idle'}
            </span>
          </div>

          {/* 3-Tier Volume Selector: Low (250/s), Medium (600/s), High (1,500/s) */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <span className="text-zinc-500 dark:text-zinc-400">Insert Volume Preset</span>
              <span className="font-mono font-semibold text-blue-600 dark:text-blue-400">
                {rateSlider.toLocaleString()} rows/sec
              </span>
            </div>
            <div className="grid grid-cols-3 gap-2">
              {[
                { label: 'Low', rate: 250, desc: '250 rows/sec' },
                { label: 'Medium', rate: 600, desc: '600 rows/sec' },
                { label: 'High', rate: 1500, desc: '1,500 rows/sec' },
              ].map((tier) => {
                const active = rateSlider === tier.rate
                return (
                  <button
                    key={tier.label}
                    type="button"
                    onClick={() => onRateSliderChange(tier.rate)}
                    className={`px-3 py-2 rounded-lg border text-left transition-all ${
                      active
                        ? 'bg-blue-50 dark:bg-blue-950/50 border-blue-500 text-blue-700 dark:text-blue-300 shadow-sm'
                        : 'bg-zinc-50 dark:bg-[#09090b] border-zinc-200 dark:border-zinc-800 text-zinc-700 dark:text-zinc-300 hover:border-zinc-300 dark:hover:border-zinc-700'
                    }`}
                  >
                    <div className="text-xs font-semibold">{tier.label}</div>
                    <div className="text-[11px] font-mono opacity-80">{tier.desc}</div>
                  </button>
                )
              })}
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            {isRunningThisDb ? (
              <button
                type="button"
                onClick={onStopIngestion}
                className="inline-flex items-center gap-2 bg-rose-600 hover:bg-rose-700 text-white font-medium text-xs px-4 py-2 rounded-lg shadow-sm transition-colors"
              >
                <Square className="w-3.5 h-3.5 fill-current" /> Stop Continuous Insert
              </button>
            ) : (
              <button
                type="button"
                onClick={onStartIngestion}
                disabled={!connected || !selectedUseCase}
                className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium text-xs px-4 py-2 rounded-lg shadow-sm transition-colors"
              >
                <Play className="w-3.5 h-3.5 fill-current" /> Start Continuous Insert
              </button>
            )}

            <button
              type="button"
              onClick={() => onBurstInsert(50)}
              disabled={!connected || !selectedUseCase || bursting}
              className="inline-flex items-center gap-1.5 bg-white dark:bg-zinc-900 hover:bg-zinc-50 dark:hover:bg-zinc-800 text-zinc-700 dark:text-zinc-200 border border-zinc-200 dark:border-zinc-700 disabled:opacity-50 text-xs font-medium px-3 py-2 rounded-lg transition-colors"
            >
              <Zap className="w-3.5 h-3.5 text-amber-500" /> +50 Rows
            </button>

            <button
              type="button"
              onClick={() => onBurstInsert(250)}
              disabled={!connected || !selectedUseCase || bursting}
              className="inline-flex items-center gap-1.5 bg-white dark:bg-zinc-900 hover:bg-zinc-50 dark:hover:bg-zinc-800 text-zinc-700 dark:text-zinc-200 border border-zinc-200 dark:border-zinc-700 disabled:opacity-50 text-xs font-medium px-3 py-2 rounded-lg transition-colors"
            >
              <Zap className="w-3.5 h-3.5 text-amber-500" /> +250 Burst
            </button>
          </div>

          {insertSummary && !isRunningThisDb && (
            <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800/40 text-blue-800 dark:text-blue-300 rounded-lg px-3 py-2 text-xs flex items-center gap-2">
              <Database className="w-4 h-4 shrink-0" />
              <span>{insertSummary}</span>
            </div>
          )}

          {ingestion.last_error && (
            <p className="text-xs text-rose-600 dark:text-rose-400 font-mono">
              Stream error: {ingestion.last_error}
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
