import React, { useState, useEffect, useRef, useMemo } from 'react'
import ReactECharts from 'echarts-for-react'
import {
  Play,
  RotateCcw,
  Copy,
  Check,
  Sparkles,
  BookOpen,
  Lightbulb,
  AlertTriangle,
  ExternalLink,
  Loader2,
  Clock,
  Terminal,
  SearchCheck,
  X,
  ChevronDown,
  FolderKanban,
  Wand2,
  Layers,
  Server,
  Plus,
} from 'lucide-react'
import { format, isValid, parseISO } from 'date-fns'
import type {
  AlloyDBCluster,
  AiSubject,
  AiFunctionMeta,
  AiDemoItem,
  QueryResult,
  UseCaseInfo,
  AiCapabilities,
} from '../api'
import { executeSqlQuery, inspectAiCapabilities } from '../api'

interface AiFunctionStudioProps {
  selectedCluster: AlloyDBCluster | null
  selectedUseCase: UseCaseInfo | null
  connected: boolean
  subjects: AiSubject[]
  functions: AiFunctionMeta[]
  demos: Record<string, AiDemoItem[]>
  darkMode: boolean
  onOpenCreateReadPool: () => void
}

function formatCellValue(val: unknown): string {
  if (val === null || val === undefined) return '—'
  if (typeof val === 'string') {
    if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(val)) {
      const d = parseISO(val)
      if (isValid(d)) return format(d, 'MMM dd, yyyy HH:mm:ss')
    }
    return val
  }
  if (typeof val === 'object') {
    return JSON.stringify(val, null, 2)
  }
  return String(val)
}

export const AiFunctionStudio: React.FC<AiFunctionStudioProps> = ({
  selectedCluster,
  selectedUseCase,
  connected,
  subjects,
  functions,
  demos,
  darkMode,
  onOpenCreateReadPool,
}) => {
  const [selectedSubjectId, setSelectedSubjectId] = useState<string>('filtering_ranking')
  const [selectedFuncId, setSelectedFuncId] = useState<string>('ai_if')
  const [exampleIdx, setExampleIdx] = useState<number>(0)
  const [targetMode, setTargetMode] = useState<'primary' | 'read_pool'>('primary')
  const [selectedReadPoolUri, setSelectedReadPoolUri] = useState<string>('')

  const readyReadPools = useMemo(
    () => (selectedCluster?.read_pools || []).filter((rp) => rp.state === 'READY'),
    [selectedCluster?.read_pools],
  )

  useEffect(() => {
    if (readyReadPools.length > 0) {
      setSelectedReadPoolUri((prev) =>
        readyReadPools.some((rp) => rp.instance_uri === prev)
          ? prev
          : readyReadPools[0].instance_uri,
      )
    } else {
      setSelectedReadPoolUri('')
      setTargetMode('primary')
    }
  }, [readyReadPools])

  const [subjectOpen, setSubjectOpen] = useState(false)
  const [funcOpen, setFuncOpen] = useState(false)
  const subjectRef = useRef<HTMLDivElement>(null)
  const funcRef = useRef<HTMLDivElement>(null)

  const [sqlText, setSqlText] = useState<string>('')
  const [running, setRunning] = useState(false)
  const [result, setResult] = useState<QueryResult | null>(null)
  const [queryError, setQueryError] = useState<{ error: string; hint?: string | null } | null>(null)
  const [copied, setCopied] = useState(false)

  // Cluster AI Inspector modal
  const [inspectOpen, setInspectOpen] = useState(false)
  const [inspecting, setInspecting] = useState(false)
  const [capabilities, setCapabilities] = useState<AiCapabilities | null>(null)
  const [inspectError, setInspectError] = useState<string | null>(null)

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (subjectRef.current && !subjectRef.current.contains(e.target as Node)) {
        setSubjectOpen(false)
      }
      if (funcRef.current && !funcRef.current.contains(e.target as Node)) {
        setFuncOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const activeSubject = useMemo(
    () => subjects.find((s) => s.id === selectedSubjectId) || subjects[0] || null,
    [subjects, selectedSubjectId],
  )

  const functionsInSubject = useMemo(
    () => functions.filter((f) => f.subject_id === (activeSubject?.id || selectedSubjectId)),
    [functions, activeSubject?.id, selectedSubjectId],
  )

  // Ensure selectedFuncId belongs to current subject
  useEffect(() => {
    if (
      functionsInSubject.length > 0 &&
      !functionsInSubject.some((f) => f.id === selectedFuncId)
    ) {
      setSelectedFuncId(functionsInSubject[0].id)
      setExampleIdx(0)
    }
  }, [functionsInSubject, selectedFuncId])

  const activeFunc =
    functionsInSubject.find((f) => f.id === selectedFuncId) ||
    functionsInSubject[0] ||
    functions[0] ||
    null

  const examples = (activeFunc && demos[activeFunc.id]) || []
  const safeExampleIdx = exampleIdx < examples.length ? exampleIdx : 0
  const activeDemo = examples[safeExampleIdx] || null

  useEffect(() => {
    if (activeDemo?.sql) {
      setSqlText(activeDemo.sql)
      setResult(null)
      setQueryError(null)
    }
  }, [selectedFuncId, safeExampleIdx, selectedUseCase?.id, activeDemo?.sql])

  const handleRun = async () => {
    if (!selectedUseCase || !connected || !sqlText.trim()) return
    setRunning(true)
    setQueryError(null)
    try {
      const targetUri =
        targetMode === 'read_pool' && selectedReadPoolUri ? selectedReadPoolUri : null
      const res = await executeSqlQuery(selectedUseCase.db_name, sqlText, true, targetUri)
      setResult(res)
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: unknown } }; message?: string }
      const detail = axiosErr?.response?.data?.detail
      if (detail && typeof detail === 'object' && 'error' in detail) {
        setQueryError(detail as { error: string; hint?: string | null })
      } else {
        setQueryError({
          error: typeof detail === 'string' ? detail : axiosErr?.message || 'Query execution failed',
        })
      }
      setResult(null)
    } finally {
      setRunning(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(sqlText)
    setCopied(true)
    setTimeout(() => setCopied(false), 1800)
  }

  const handleInspect = async () => {
    if (!selectedUseCase || !connected) return
    setInspectOpen(true)
    setInspecting(true)
    setInspectError(null)
    try {
      const caps = await inspectAiCapabilities(selectedUseCase.db_name)
      setCapabilities(caps)
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setInspectError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Inspection failed')
    } finally {
      setInspecting(false)
    }
  }

  // Optional ECharts visualization for ai.classify / sentiment (bar) or ai.forecast (line)
  const buildVizOption = () => {
    if (!result || result.rows.length === 0 || !activeDemo) return null

    if (activeDemo.viz_hint === 'bar' && result.columns.length >= 2) {
      const labelCol = result.columns[0]
      const valueCol = result.columns[1]
      const labels = result.rows.map((r) => String(r[labelCol] ?? 'Unknown'))
      const values = result.rows.map((r) => Number(r[valueCol] ?? 0))
      return {
        color: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'],
        tooltip: {
          trigger: 'axis',
          backgroundColor: darkMode ? 'rgba(12,12,15,0.95)' : 'rgba(255,255,255,0.95)',
          borderColor: darkMode ? '#27272a' : '#e4e4e7',
          textStyle: { color: darkMode ? '#fafafa' : '#09090b' },
        },
        grid: { top: 20, right: 20, bottom: 36, left: 48 },
        xAxis: {
          type: 'category',
          data: labels,
          axisLabel: { color: darkMode ? '#a1a1aa' : '#71717a', fontSize: 11 },
        },
        yAxis: {
          type: 'value',
          splitLine: { lineStyle: { color: darkMode ? '#1e1e24' : '#f4f4f5' } },
          axisLabel: { color: darkMode ? '#a1a1aa' : '#71717a', fontFamily: 'JetBrains Mono' },
        },
        series: [
          {
            name: valueCol,
            type: 'bar',
            barMaxWidth: 44,
            itemStyle: { borderRadius: [6, 6, 0, 0] },
            data: values,
          },
        ],
      }
    }

    if (activeDemo.viz_hint === 'forecast' && result.columns.length >= 1) {
      const firstVal = result.rows[0][result.columns[0]]
      let nums: number[] = []
      if (Array.isArray(firstVal)) {
        nums = firstVal.map((v) => Number(v)).filter((n) => !Number.isNaN(n))
      } else if (typeof firstVal === 'string') {
        try {
          const parsed = JSON.parse(firstVal)
          if (Array.isArray(parsed)) nums = parsed.map(Number).filter((n) => !Number.isNaN(n))
        } catch {
          nums = []
        }
      }
      if (nums.length > 0) {
        return {
          color: ['#f97316'],
          tooltip: {
            trigger: 'axis',
            backgroundColor: darkMode ? 'rgba(12,12,15,0.95)' : 'rgba(255,255,255,0.95)',
            borderColor: darkMode ? '#27272a' : '#e4e4e7',
            textStyle: { color: darkMode ? '#fafafa' : '#09090b' },
          },
          grid: { top: 20, right: 20, bottom: 28, left: 52 },
          xAxis: {
            type: 'category',
            data: nums.map((_, i) => `Horizon +${i + 1}`),
            axisLabel: { color: darkMode ? '#a1a1aa' : '#71717a', fontFamily: 'JetBrains Mono' },
          },
          yAxis: {
            type: 'value',
            splitLine: { lineStyle: { color: darkMode ? '#1e1e24' : '#f4f4f5' } },
            axisLabel: { color: darkMode ? '#a1a1aa' : '#71717a', fontFamily: 'JetBrains Mono' },
          },
          series: [
            {
              name: result.columns[0],
              type: 'line',
              smooth: true,
              symbolSize: 8,
              lineStyle: { width: 3, type: 'dashed' },
              data: nums,
            },
          ],
        }
      }
    }
    return null
  }

  const vizOption = buildVizOption()

  return (
    <div className="space-y-4">
      <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-sm">
        {/* Header & Cascading Dropdowns (Subject -> AI Function -> 2 Examples) */}
        <div className="p-5 border-b border-zinc-200 dark:border-zinc-800 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-blue-500" />
              <h2 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50">
                AlloyDB AI Query Engine Explorer —{' '}
                <span className="text-blue-600 dark:text-blue-400">
                  {selectedUseCase?.name || 'Select Use Case'}
                </span>
              </h2>
            </div>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={handleInspect}
                disabled={!connected || !selectedUseCase}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-zinc-600 dark:text-zinc-300 hover:text-blue-600 dark:hover:text-blue-400 disabled:opacity-40 transition-colors"
              >
                <SearchCheck className="w-3.5 h-3.5" /> Inspect Cluster{' '}
                <code className="font-mono">ai.*</code>
              </button>
              <a
                href="https://docs.cloud.google.com/alloydb/docs/ai/ai-query-engine-landing"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 dark:text-blue-400 hover:underline"
              >
                Official Docs <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>

          {/* Cascading Dropdown Row */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Dropdown 1: Subject */}
            <div className="relative z-30" ref={subjectRef}>
              <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                Step 1: Choose AI Subject ({subjects.length} Subjects)
              </label>
              <button
                type="button"
                onClick={() => {
                  setSubjectOpen((o) => !o)
                  setFuncOpen(false)
                }}
                className="w-full flex items-center justify-between gap-2.5 bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700 rounded-lg px-3.5 py-2.5 text-left transition-all"
              >
                {activeSubject ? (
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div
                      className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0"
                      style={{
                        backgroundColor: `${activeSubject.accent}1a`,
                        color: activeSubject.accent,
                      }}
                    >
                      <FolderKanban className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <div className="text-sm font-semibold text-zinc-950 dark:text-zinc-100 truncate">
                        {activeSubject.name}
                      </div>
                      <div className="text-xs text-zinc-500 dark:text-zinc-400 truncate">
                        {functionsInSubject.length}{' '}
                        {functionsInSubject.length === 1 ? 'AI function' : 'AI functions'} available
                      </div>
                    </div>
                  </div>
                ) : (
                  <span className="text-sm text-zinc-500">Select a subject...</span>
                )}
                <ChevronDown
                  className={`w-4 h-4 text-zinc-400 shrink-0 transition-transform ${
                    subjectOpen ? 'rotate-180' : ''
                  }`}
                />
              </button>

              {subjectOpen && (
                <div className="absolute left-0 right-0 mt-1.5 bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-xl py-1.5 z-50">
                  {subjects.map((sub) => {
                    const count = functions.filter((f) => f.subject_id === sub.id).length
                    const isActive = sub.id === activeSubject?.id
                    return (
                      <button
                        key={sub.id}
                        type="button"
                        onClick={() => {
                          setSelectedSubjectId(sub.id)
                          setExampleIdx(0)
                          setSubjectOpen(false)
                        }}
                        className={`w-full px-3.5 py-2.5 text-left flex items-start gap-3 transition-colors ${
                          isActive
                            ? 'bg-blue-50 dark:bg-blue-950/50'
                            : 'hover:bg-zinc-50 dark:hover:bg-zinc-800/70'
                        }`}
                      >
                        <span
                          className="w-2.5 h-2.5 rounded-full mt-1.5 shrink-0"
                          style={{ backgroundColor: sub.accent }}
                        />
                        <div className="min-w-0 flex-1">
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-sm font-semibold text-zinc-950 dark:text-zinc-100">
                              {sub.name}
                            </span>
                            <span className="text-[11px] font-mono px-2 py-0.5 rounded-full bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-300 shrink-0">
                              {count} {count === 1 ? 'fn' : 'fns'}
                            </span>
                          </div>
                          <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">
                            {sub.description}
                          </p>
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            {/* Dropdown 2: AI Function (with 3-4 word explanation) */}
            <div className="relative z-30" ref={funcRef}>
              <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                Step 2: Choose AI Function (with short explanation)
              </label>
              <button
                type="button"
                onClick={() => {
                  setFuncOpen((o) => !o)
                  setSubjectOpen(false)
                }}
                className="w-full flex items-center justify-between gap-2.5 bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700 rounded-lg px-3.5 py-2.5 text-left transition-all"
              >
                {activeFunc ? (
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div
                      className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0"
                      style={{
                        backgroundColor: `${activeFunc.accent}1a`,
                        color: activeFunc.accent,
                      }}
                    >
                      <Wand2 className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-mono font-bold text-zinc-950 dark:text-zinc-100">
                          {activeFunc.name}
                        </span>
                        <span className="text-xs text-zinc-500 dark:text-zinc-400 truncate">
                          — {activeFunc.short_explanation}
                        </span>
                      </div>
                      <div className="text-xs text-zinc-500 dark:text-zinc-400 truncate">
                        {examples.length} ready-to-run SQL examples for {selectedUseCase?.short_name}
                      </div>
                    </div>
                  </div>
                ) : (
                  <span className="text-sm text-zinc-500">Select an AI function...</span>
                )}
                <ChevronDown
                  className={`w-4 h-4 text-zinc-400 shrink-0 transition-transform ${
                    funcOpen ? 'rotate-180' : ''
                  }`}
                />
              </button>

              {funcOpen && (
                <div className="absolute left-0 right-0 mt-1.5 bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-xl py-1.5 z-50">
                  {functionsInSubject.map((fn) => {
                    const isActive = fn.id === activeFunc?.id
                    return (
                      <button
                        key={fn.id}
                        type="button"
                        onClick={() => {
                          setSelectedFuncId(fn.id)
                          setExampleIdx(0)
                          setFuncOpen(false)
                        }}
                        className={`w-full px-3.5 py-2.5 text-left flex items-center justify-between gap-3 transition-colors ${
                          isActive
                            ? 'bg-blue-50 dark:bg-blue-950/50'
                            : 'hover:bg-zinc-50 dark:hover:bg-zinc-800/70'
                        }`}
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-2">
                            <span
                              className="text-xs font-mono font-bold px-2 py-0.5 rounded"
                              style={{
                                backgroundColor: `${fn.accent}1f`,
                                color: fn.accent,
                              }}
                            >
                              {fn.name}
                            </span>
                            <span className="text-sm font-medium text-zinc-900 dark:text-zinc-100">
                              {fn.short_explanation}
                            </span>
                          </div>
                        </div>
                        <span className="text-[11px] font-mono text-zinc-400 shrink-0">
                          2 examples
                        </span>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>
          </div>

          {/* Step 3: 2 Query Examples Selector */}
          {examples.length > 0 && (
            <div>
              <div className="text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-2">
                Step 3: Pick Query Example ({examples.length} Examples for{' '}
                <span className="font-mono">{activeFunc?.name}</span>)
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {examples.map((ex, idx) => {
                  const isSelected = idx === safeExampleIdx
                  return (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => setExampleIdx(idx)}
                      className={`text-left p-3.5 rounded-xl border transition-all ${
                        isSelected
                          ? 'bg-blue-50/70 dark:bg-blue-950/35 border-blue-500/70 shadow-sm'
                          : 'bg-zinc-50/70 dark:bg-[#09090b] border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span
                          className={`text-xs font-semibold ${
                            isSelected
                              ? 'text-blue-700 dark:text-blue-300'
                              : 'text-zinc-900 dark:text-zinc-100'
                          }`}
                        >
                          {ex.title}
                        </span>
                        <span
                          className={`text-[10px] font-mono uppercase px-1.5 py-0.5 rounded ${
                            isSelected
                              ? 'bg-blue-600 text-white'
                              : 'bg-zinc-200 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400'
                          }`}
                        >
                          #{idx + 1}
                        </span>
                      </div>
                      <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1 line-clamp-2">
                        {ex.customer_pitch}
                      </p>
                    </button>
                  )
                })}
              </div>
            </div>
          )}
        </div>

        {/* Customer Presentation Explanation Card */}
        {activeFunc && activeDemo && (
          <div className="p-5 bg-zinc-50/70 dark:bg-[#09090b]/50 border-b border-zinc-200 dark:border-zinc-800">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className="text-xs font-mono font-semibold px-2 py-0.5 rounded-md"
                style={{
                  backgroundColor: `${activeFunc.accent}1f`,
                  color: activeFunc.accent,
                }}
              >
                {activeFunc.name}
              </span>
              <span className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
                ({activeFunc.short_explanation})
              </span>
              <h3 className="text-base font-bold text-zinc-950 dark:text-zinc-50 tracking-tight">
                {activeDemo.title}
              </h3>
            </div>
            <p className="text-sm text-zinc-600 dark:text-zinc-400 mt-1">{activeFunc.tagline}</p>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mt-4">
              <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-lg p-3.5">
                <div className="flex items-center gap-1.5 text-xs font-semibold text-zinc-900 dark:text-zinc-100 mb-1">
                  <BookOpen className="w-3.5 h-3.5 text-blue-500" /> What It Does
                </div>
                <p className="text-xs text-zinc-600 dark:text-zinc-400 leading-relaxed">
                  {activeFunc.how_it_works}
                </p>
              </div>

              <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-lg p-3.5">
                <div className="flex items-center gap-1.5 text-xs font-semibold text-zinc-900 dark:text-zinc-100 mb-1">
                  <Sparkles className="w-3.5 h-3.5 text-emerald-500" /> Why Customers Care
                </div>
                <p className="text-xs text-zinc-600 dark:text-zinc-400 leading-relaxed">
                  {activeFunc.why_customers_care}
                </p>
              </div>

              <div className="bg-blue-50/70 dark:bg-blue-950/25 border border-blue-200/80 dark:border-blue-800/40 rounded-lg p-3.5">
                <div className="flex items-center gap-1.5 text-xs font-semibold text-blue-900 dark:text-blue-300 mb-1">
                  <Lightbulb className="w-3.5 h-3.5 text-amber-500" /> Customer Talk Track
                </div>
                <p className="text-xs text-blue-900/80 dark:text-blue-200/85 leading-relaxed">
                  {activeDemo.customer_pitch}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* SQL Editor */}
        <div className="p-5 space-y-3">
          {/* Query Target Bar: Primary vs Read Pool */}
          <div className="flex flex-wrap items-center justify-between gap-3 p-3 rounded-xl bg-zinc-50 dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
                Run AI Query On:
              </span>
              <div className="inline-flex bg-zinc-200/70 dark:bg-zinc-900 p-0.5 rounded-lg border border-zinc-200 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setTargetMode('primary')}
                  className={`inline-flex items-center gap-1.5 text-xs font-medium px-3 py-1.5 rounded-md transition-all ${
                    targetMode === 'primary'
                      ? 'bg-white dark:bg-zinc-800 text-blue-600 dark:text-blue-400 shadow-sm'
                      : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'
                  }`}
                >
                  <Server className="w-3.5 h-3.5" />
                  Primary ({selectedCluster?.primary_instance_id || 'default'})
                </button>

                {readyReadPools.length > 0 && (
                  <button
                    type="button"
                    onClick={() => setTargetMode('read_pool')}
                    className={`inline-flex items-center gap-1.5 text-xs font-medium px-3 py-1.5 rounded-md transition-all ${
                      targetMode === 'read_pool'
                        ? 'bg-violet-600 text-white shadow-sm'
                        : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'
                    }`}
                  >
                    <Layers className="w-3.5 h-3.5" />
                    Read Pool ({readyReadPools.find((r) => r.instance_uri === selectedReadPoolUri)?.instance_id || readyReadPools[0].instance_id})
                  </button>
                )}
              </div>

              {readyReadPools.length > 1 && targetMode === 'read_pool' && (
                <select
                  value={selectedReadPoolUri}
                  onChange={(e) => setSelectedReadPoolUri(e.target.value)}
                  className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-700 rounded-lg px-2.5 py-1.5 text-xs font-mono text-zinc-900 dark:text-zinc-100"
                >
                  {readyReadPools.map((rp) => (
                    <option key={rp.instance_uri} value={rp.instance_uri}>
                      {rp.instance_id}
                    </option>
                  ))}
                </select>
              )}

              {readyReadPools.length === 0 && selectedCluster && (
                <button
                  type="button"
                  onClick={onOpenCreateReadPool}
                  className="inline-flex items-center gap-1 text-xs font-medium text-violet-600 dark:text-violet-400 hover:bg-violet-50 dark:hover:bg-violet-950/40 px-2.5 py-1 rounded-lg transition-colors"
                >
                  <Plus className="w-3.5 h-3.5" /> No Read Pool — Create One
                </button>
              )}
            </div>

            {targetMode === 'read_pool' && (
              <span className="text-[11px] font-medium text-violet-600 dark:text-violet-400">
                Offloading AI reads to Read Pool while Primary handles inserts
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-xs text-zinc-500 dark:text-zinc-400">
              <Terminal className="w-3.5 h-3.5" />
              <span>
                Interactive SQL Query on{' '}
                <span className="font-mono font-semibold text-zinc-800 dark:text-zinc-200">
                  {selectedUseCase?.db_name || '—'}
                </span>
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-lg border border-zinc-200 dark:border-zinc-800 text-zinc-600 dark:text-zinc-300 hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
              >
                {copied ? (
                  <Check className="w-3.5 h-3.5 text-emerald-500" />
                ) : (
                  <Copy className="w-3.5 h-3.5" />
                )}
                {copied ? 'Copied' : 'Copy'}
              </button>
              <button
                type="button"
                onClick={() => activeDemo && setSqlText(activeDemo.sql)}
                className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-lg border border-zinc-200 dark:border-zinc-800 text-zinc-600 dark:text-zinc-300 hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" /> Reset Demo SQL
              </button>
              <button
                type="button"
                onClick={handleRun}
                disabled={!connected || !selectedUseCase || running}
                className="inline-flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium text-xs px-4 py-1.5 rounded-lg shadow-sm transition-colors"
              >
                {running ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" /> Running AI Query...
                  </>
                ) : (
                  <>
                    <Play className="w-3.5 h-3.5 fill-current" /> Run AI Query
                  </>
                )}
              </button>
            </div>
          </div>

          <textarea
            value={sqlText}
            onChange={(e) => setSqlText(e.target.value)}
            rows={10}
            spellCheck={false}
            className="w-full font-mono text-xs leading-relaxed bg-zinc-950 text-zinc-100 border border-zinc-800 rounded-xl p-4 focus:outline-none focus:ring-2 focus:ring-blue-500/50 resize-y"
          />

          {/* Error Box */}
          {queryError && (
            <div className="bg-rose-50 dark:bg-rose-900/20 border border-rose-200 dark:border-rose-800/40 text-rose-800 dark:text-rose-300 rounded-xl p-4 space-y-2">
              <div className="flex items-start gap-2.5 text-xs">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                <div className="font-mono break-all">{queryError.error}</div>
              </div>
              {queryError.hint && (
                <div className="text-xs bg-white/70 dark:bg-zinc-950/60 border border-rose-200/70 dark:border-rose-800/40 rounded-lg p-3 text-zinc-800 dark:text-zinc-200">
                  <span className="font-semibold">Troubleshooting Tip: </span>
                  {queryError.hint}
                </div>
              )}
            </div>
          )}

          {/* Optional ECharts Visualization (1 Chart Per Row) */}
          {vizOption && (
            <div className="bg-zinc-50 dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-xl p-4">
              <div className="text-xs font-semibold text-zinc-700 dark:text-zinc-300 mb-2">
                Visual Output ({activeFunc?.name})
              </div>
              <ReactECharts option={vizOption} style={{ height: 240 }} notMerge />
            </div>
          )}

          {/* Query Results Table */}
          {result && (
            <div className="border border-zinc-200 dark:border-zinc-800 rounded-xl overflow-hidden">
              <div className="px-4 py-2.5 bg-zinc-50 dark:bg-zinc-900/80 border-b border-zinc-200 dark:border-zinc-800 flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="flex items-center gap-2.5">
                  <span className="font-semibold text-zinc-800 dark:text-zinc-200">
                    Query Results ({result.row_count} {result.row_count === 1 ? 'row' : 'rows'})
                  </span>
                  {result.executed_instance && (
                    <span
                      className={`inline-flex items-center gap-1 font-mono text-[11px] font-medium px-2 py-0.5 rounded-full ${
                        result.is_read_pool
                          ? 'bg-violet-100 text-violet-700 dark:bg-violet-900/40 dark:text-violet-300'
                          : 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300'
                      }`}
                    >
                      {result.is_read_pool ? 'Read Pool' : 'Primary'}: {result.executed_instance}
                    </span>
                  )}
                </div>
                <span className="inline-flex items-center gap-1 font-mono text-zinc-500 dark:text-zinc-400">
                  <Clock className="w-3.5 h-3.5" /> {result.elapsed_ms} ms
                </span>
              </div>

              {result.rows.length === 0 ? (
                <div className="p-6 text-center text-xs text-zinc-500 dark:text-zinc-400">
                  Query executed successfully and returned 0 rows.
                </div>
              ) : (
                <div className="overflow-x-auto max-h-[420px]">
                  <table className="w-full text-left border-collapse">
                    <thead className="sticky top-0 bg-zinc-100 dark:bg-zinc-900 z-10 text-[11px] uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
                      <tr>
                        {result.columns.map((col) => (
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
                      {result.rows.map((row, idx) => (
                        <tr
                          key={idx}
                          className="hover:bg-zinc-50 dark:hover:bg-zinc-800/50 transition-colors"
                        >
                          {result.columns.map((col) => {
                            const formatted = formatCellValue(row[col])
                            const isLong = formatted.length > 60
                            return (
                              <td
                                key={col}
                                className={`px-3.5 py-2.5 align-top text-zinc-900 dark:text-zinc-200 ${
                                  isLong
                                    ? 'min-w-[260px] max-w-[460px] whitespace-pre-wrap'
                                    : 'whitespace-nowrap font-mono'
                                }`}
                              >
                                {formatted}
                              </td>
                            )
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Inspect AI Capabilities Modal */}
      {inspectOpen && (
        <div className="fixed inset-0 z-50 bg-zinc-950/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-2xl w-full max-w-2xl max-h-[80vh] flex flex-col overflow-hidden">
            <div className="px-5 py-4 border-b border-zinc-200 dark:border-zinc-800 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50">
                Cluster AI Query Engine Capabilities
              </h3>
              <button
                type="button"
                onClick={() => setInspectOpen(false)}
                className="p-1 rounded-lg text-zinc-400 hover:text-zinc-700 dark:hover:text-zinc-200 hover:bg-zinc-100 dark:hover:bg-zinc-800"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 overflow-y-auto space-y-4 text-xs">
              {inspecting ? (
                <div className="flex items-center gap-2 text-zinc-500">
                  <Loader2 className="w-4 h-4 animate-spin" /> Inspecting database{' '}
                  <span className="font-mono">{selectedUseCase?.db_name}</span>...
                </div>
              ) : inspectError ? (
                <div className="text-rose-600 dark:text-rose-400 font-mono">{inspectError}</div>
              ) : capabilities ? (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="p-3 rounded-lg bg-zinc-50 dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800">
                      <div className="text-zinc-500">google_ml_integration</div>
                      <div className="font-mono font-semibold text-sm mt-1">
                        {capabilities.google_ml_integration_version || 'Not installed'}
                      </div>
                    </div>
                    <div className="p-3 rounded-lg bg-zinc-50 dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800">
                      <div className="text-zinc-500">Installed ai.* Functions</div>
                      <div className="font-mono font-semibold text-sm mt-1">
                        {capabilities.installed_ai_functions.length}
                      </div>
                    </div>
                  </div>

                  <div>
                    <div className="font-semibold text-zinc-800 dark:text-zinc-200 mb-2">
                      Database Flags
                    </div>
                    <div className="space-y-1.5 font-mono">
                      {Object.entries(capabilities.flags).map(([k, v]) => (
                        <div
                          key={k}
                          className="flex items-center justify-between px-3 py-1.5 rounded bg-zinc-50 dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800"
                        >
                          <span className="text-zinc-600 dark:text-zinc-400 truncate">{k}</span>
                          <span
                            className={`font-semibold ${
                              v === 'on' ? 'text-emerald-500' : 'text-amber-500'
                            }`}
                          >
                            {v}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {capabilities.installed_ai_functions.length > 0 && (
                    <div>
                      <div className="font-semibold text-zinc-800 dark:text-zinc-200 mb-2">
                        Registered <code className="font-mono">ai.*</code> Functions
                      </div>
                      <div className="max-h-52 overflow-y-auto space-y-1 font-mono text-[11px]">
                        {capabilities.installed_ai_functions.map((f, i) => (
                          <div
                            key={`${f.name}-${i}`}
                            className="px-2.5 py-1.5 rounded bg-zinc-50 dark:bg-zinc-900 border border-zinc-200/70 dark:border-zinc-800"
                          >
                            <span className="text-blue-600 dark:text-blue-400 font-semibold">
                              {f.name}
                            </span>
                            <span className="text-zinc-500">({f.args})</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              ) : null}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
