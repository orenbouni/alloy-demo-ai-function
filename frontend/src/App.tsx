import React, { useState, useEffect, useCallback } from 'react'
import { Sun, Moon, Sparkles, Database, Table2 } from 'lucide-react'
import {
  fetchHealth,
  fetchClusters,
  connectToCluster,
  fetchUseCases,
  provisionUseCase,
  fetchRecentRows,
  fetchAiCatalog,
  fetchIngestionStatus,
  startIngestion,
  updateIngestionRate,
  stopIngestion,
  burstInsert,
  type AlloyDBCluster,
  type UseCaseInfo,
  type AiSubject,
  type AiFunctionMeta,
  type AiDemoItem,
  type IngestionStatus,
  type QueryResult,
} from './api'
import { ClusterConnectionBar } from './components/ClusterConnectionBar'
import { UseCaseControlPanel } from './components/UseCaseControlPanel'
import { LiveMetricsRow } from './components/LiveMetricsRow'
import { AiFunctionStudio } from './components/AiFunctionStudio'
import { DataExplorerTable } from './components/DataExplorerTable'
import { ReadPoolModal } from './components/ReadPoolModal'

const DEFAULT_INGESTION: IngestionStatus = {
  running: false,
  use_case_id: null,
  db_name: null,
  rows_per_sec: 250,
  session_inserted: 0,
  total_rows_in_db: 0,
  db_size_pretty: null,
  db_size_bytes: 0,
  last_error: null,
  started_at: null,
  history: [],
}

export default function App() {
  const [darkMode, setDarkMode] = useState(true)
  const [activeTab, setActiveTab] = useState<'studio' | 'explorer'>('studio')

  // Cluster discovery & connection state
  const [projectId, setProjectId] = useState('my-db-demos')
  const [clusters, setClusters] = useState<AlloyDBCluster[]>([])
  const [loadingClusters, setLoadingClusters] = useState(false)
  const [selectedCluster, setSelectedCluster] = useState<AlloyDBCluster | null>(null)
  const [connected, setConnected] = useState(false)
  const [connecting, setConnecting] = useState(false)
  const [connectionError, setConnectionError] = useState<string | null>(null)
  const [serverVersion, setServerVersion] = useState('')
  const [readPoolModalOpen, setReadPoolModalOpen] = useState(false)

  // Use cases & provisioning
  const [useCases, setUseCases] = useState<UseCaseInfo[]>([])
  const [selectedUseCase, setSelectedUseCase] = useState<UseCaseInfo | null>(null)
  const [provisioning, setProvisioning] = useState(false)
  const [provisionMessage, setProvisionMessage] = useState<string | null>(null)
  const [aiExtVersion, setAiExtVersion] = useState('')

  // Ingestion
  const [ingestion, setIngestion] = useState<IngestionStatus>(DEFAULT_INGESTION)
  const [rateSlider, setRateSlider] = useState(250)
  const [bursting, setBursting] = useState(false)
  const [insertSummary, setInsertSummary] = useState<string | null>(null)

  // AI Catalog & Live Rows
  const [aiSubjects, setAiSubjects] = useState<AiSubject[]>([])
  const [aiFunctions, setAiFunctions] = useState<AiFunctionMeta[]>([])
  const [aiDemos, setAiDemos] = useState<Record<string, AiDemoItem[]>>({})
  const [recentRows, setRecentRows] = useState<QueryResult | null>(null)
  const [loadingRows, setLoadingRows] = useState(false)

  // Sync dark mode class on <html>
  useEffect(() => {
    const root = document.documentElement
    if (darkMode) root.classList.add('dark')
    else root.classList.remove('dark')
  }, [darkMode])

  const loadClusters = useCallback(async (proj: string) => {
    setLoadingClusters(true)
    setConnectionError(null)
    try {
      const res = await fetchClusters(proj)
      setClusters(res.clusters)
      if (res.clusters.length > 0) {
        setSelectedCluster((prev) => {
          if (prev && res.clusters.some((c) => c.cluster_name === prev.cluster_name)) return prev
          return res.clusters.find((c) => c.primary_state === 'READY') || res.clusters[0]
        })
      } else {
        setSelectedCluster(null)
      }
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setConnectionError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Failed to load clusters')
    } finally {
      setLoadingClusters(false)
    }
  }, [])

  const loadUseCases = useCallback(async () => {
    try {
      const res = await fetchUseCases()
      setUseCases(res.use_cases)
      setSelectedUseCase((prev) => {
        if (prev) {
          return res.use_cases.find((u) => u.id === prev.id) || res.use_cases[0]
        }
        return res.use_cases[0] || null
      })
    } catch {
      // ignore initial load error
    }
  }, [])

  // Initial bootstrap
  useEffect(() => {
    ;(async () => {
      try {
        const h = await fetchHealth()
        const proj = h.default_project || 'my-db-demos'
        setProjectId(proj)
        setConnected(h.connected)
        await Promise.all([loadClusters(proj), loadUseCases()])
      } catch {
        await loadUseCases()
      }
    })()
  }, [loadClusters, loadUseCases])

  // Load AI demos whenever use case changes
  useEffect(() => {
    if (!selectedUseCase) return
    fetchAiCatalog(selectedUseCase.id)
      .then((res) => {
        setAiSubjects(res.subjects)
        setAiFunctions(res.functions)
        setAiDemos(res.demos)
      })
      .catch(() => {})
  }, [selectedUseCase?.id])

  // Poll ingestion status when streaming
  useEffect(() => {
    if (!connected) return
    const timer = setInterval(async () => {
      try {
        const st = await fetchIngestionStatus()
        setIngestion(st)
      } catch {
        // ignore transient poll error
      }
    }, 1500)
    return () => clearInterval(timer)
  }, [connected])

  const handleConnect = async (params: {
    ip_type: 'PUBLIC' | 'PRIVATE' | 'DIRECT'
    direct_host: string
    direct_port: number
    db_user: string
    db_password: string
    use_iam_auth: boolean
  }) => {
    setConnecting(true)
    setConnectionError(null)
    try {
      const res = await connectToCluster({
        project_id: projectId,
        region: selectedCluster?.region || '',
        cluster_id: selectedCluster?.cluster_id || params.direct_host,
        instance_id: selectedCluster?.primary_instance_id || '',
        instance_uri: selectedCluster?.primary_instance_uri || '',
        ...params,
      })
      setConnected(res.connected)
      setServerVersion(res.server_version)
      await loadUseCases()
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setConnectionError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Connection failed')
      setConnected(false)
    } finally {
      setConnecting(false)
    }
  }

  const refreshRows = useCallback(async (ucId: string) => {
    setLoadingRows(true)
    try {
      const rows = await fetchRecentRows(ucId, 30)
      setRecentRows(rows)
      if (typeof rows.total_rows === 'number') {
        setIngestion((prev) => ({ ...prev, total_rows_in_db: rows.total_rows! }))
      }
    } catch {
      // ignore
    } finally {
      setLoadingRows(false)
    }
  }, [])

  const handleProvision = async () => {
    if (!selectedUseCase || !connected) return
    setProvisioning(true)
    setProvisionMessage(null)
    setConnectionError(null)
    try {
      const res = await provisionUseCase(selectedUseCase.id, 40)
      setAiExtVersion(res.ai_extension_version)
      setProvisionMessage(res.notes.join(' '))
      setIngestion((prev) => ({
        ...prev,
        use_case_id: selectedUseCase.id,
        db_name: res.db_name,
        total_rows_in_db: res.total_rows,
        db_size_pretty: res.db_size_pretty,
        db_size_bytes: res.db_size_bytes,
      }))
      await loadUseCases()
      await refreshRows(selectedUseCase.id)
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setConnectionError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Provisioning failed')
    } finally {
      setProvisioning(false)
    }
  }

  const handleStartIngestion = async () => {
    if (!selectedUseCase) return
    setInsertSummary(null)
    try {
      const st = await startIngestion(selectedUseCase.id, rateSlider)
      setIngestion(st)
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setConnectionError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Failed to start ingestion')
    }
  }

  const handleStopIngestion = async () => {
    try {
      const st = await stopIngestion()
      setIngestion(st)
      if (st.db_name) {
        const sizeLabel = st.db_size_pretty ? ` • DB Size: ${st.db_size_pretty}` : ''
        setInsertSummary(
          `Insert stopped — ${st.db_name} now has ${st.total_rows_in_db.toLocaleString()} rows${sizeLabel}`,
        )
      }
    } catch {
      // ignore
    }
  }

  const handleRateChange = async (rate: number) => {
    setRateSlider(rate)
    if (ingestion.running) {
      try {
        const st = await updateIngestionRate(rate)
        setIngestion(st)
      } catch {
        // ignore
      }
    }
  }

  const handleBurst = async (count: number) => {
    if (!selectedUseCase) return
    setBursting(true)
    try {
      const res = await burstInsert(selectedUseCase.id, count)
      setIngestion((prev) => ({
        ...prev,
        total_rows_in_db: res.total_rows_in_db,
        session_inserted: res.session_inserted,
        db_size_pretty: res.db_size_pretty,
        db_size_bytes: res.db_size_bytes,
      }))
      const sizeLabel = res.db_size_pretty ? ` • DB Size: ${res.db_size_pretty}` : ''
      setInsertSummary(
        `Inserted +${res.inserted.toLocaleString()} rows into ${selectedUseCase.db_name} (Total: ${res.total_rows_in_db.toLocaleString()} rows${sizeLabel})`,
      )
      await refreshRows(selectedUseCase.id)
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setConnectionError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Burst insert failed')
    } finally {
      setBursting(false)
    }
  }

  return (
    <div className="min-h-screen bg-zinc-50 dark:bg-[#09090b] text-zinc-950 dark:text-zinc-50 transition-colors">
      <div className="max-w-[1600px] mx-auto px-4 sm:px-6 py-5 space-y-5">
        {/* Top Header */}
        <header className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center text-white shadow-sm">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-xl sm:text-2xl font-extrabold tracking-tight text-zinc-950 dark:text-zinc-50">
                AlloyDB AI Query Engine Studio
              </h1>
              <p className="text-xs text-zinc-500 dark:text-zinc-400">
                Interactive Customer Demo Workbench • Live Ingestion & In-Database AI SQL Operators
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={() => setDarkMode((d) => !d)}
            aria-label="Toggle theme"
            className="p-2.5 rounded-xl bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 text-zinc-700 dark:text-zinc-300 hover:bg-zinc-100 dark:hover:bg-zinc-800 shadow-sm transition-colors"
          >
            {darkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-blue-600" />}
          </button>
        </header>

        {/* 1. Cluster Connection Bar */}
        <ClusterConnectionBar
          projectId={projectId}
          onProjectIdChange={setProjectId}
          clusters={clusters}
          loadingClusters={loadingClusters}
          onRefreshClusters={() => loadClusters(projectId)}
          selectedCluster={selectedCluster}
          onSelectCluster={setSelectedCluster}
          connected={connected}
          connecting={connecting}
          connectionError={connectionError}
          serverVersion={serverVersion}
          onOpenCreateReadPool={() => setReadPoolModalOpen(true)}
          onConnect={handleConnect}
        />

        {/* 2 & 3. Use Case Database + Continuous Ingestion Controls */}
        <UseCaseControlPanel
          useCases={useCases}
          selectedUseCase={selectedUseCase}
          onSelectUseCase={(uc) => {
            setSelectedUseCase(uc)
            setProvisionMessage(null)
            setRecentRows(null)
          }}
          connected={connected}
          provisioning={provisioning}
          provisionMessage={provisionMessage}
          onProvision={handleProvision}
          ingestion={ingestion}
          rateSlider={rateSlider}
          onRateSliderChange={handleRateChange}
          onStartIngestion={handleStartIngestion}
          onStopIngestion={handleStopIngestion}
          onBurstInsert={handleBurst}
          bursting={bursting}
          insertSummary={insertSummary}
        />

        {/* KPI Cards + Live Throughput Chart */}
        <LiveMetricsRow
          selectedUseCase={selectedUseCase}
          ingestion={ingestion}
          aiExtVersion={aiExtVersion}
          darkMode={darkMode}
        />

        {/* Workspace Navigation Tabs */}
        <div className="flex items-center gap-6 border-b border-zinc-200 dark:border-zinc-800">
          <button
            type="button"
            onClick={() => setActiveTab('studio')}
            className={`pb-3 text-sm font-semibold border-b-2 transition-colors flex items-center gap-2 ${
              activeTab === 'studio'
                ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                : 'border-transparent text-zinc-500 hover:text-zinc-800 dark:hover:text-zinc-200'
            }`}
          >
            <Sparkles className="w-4 h-4" /> AI Query Engine Studio ({aiFunctions.length || 10} Functions)
          </button>
          <button
            type="button"
            onClick={() => {
              setActiveTab('explorer')
              if (connected && selectedUseCase && !recentRows) {
                refreshRows(selectedUseCase.id)
              }
            }}
            className={`pb-3 text-sm font-semibold border-b-2 transition-colors flex items-center gap-2 ${
              activeTab === 'explorer'
                ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                : 'border-transparent text-zinc-500 hover:text-zinc-800 dark:hover:text-zinc-200'
            }`}
          >
            <Table2 className="w-4 h-4" /> Live Data Explorer
          </button>
        </div>

        {/* Main Workspace */}
        {activeTab === 'studio' ? (
          <AiFunctionStudio
            selectedCluster={selectedCluster}
            selectedUseCase={selectedUseCase}
            connected={connected}
            subjects={aiSubjects}
            functions={aiFunctions}
            demos={aiDemos}
            darkMode={darkMode}
            onOpenCreateReadPool={() => setReadPoolModalOpen(true)}
          />
        ) : (
          <DataExplorerTable
            selectedUseCase={selectedUseCase}
            data={recentRows}
            loading={loadingRows}
            onRefresh={() => selectedUseCase && refreshRows(selectedUseCase.id)}
            connected={connected}
          />
        )}

        <ReadPoolModal
          open={readPoolModalOpen}
          onClose={() => setReadPoolModalOpen(false)}
          projectId={projectId}
          cluster={selectedCluster}
          onCreated={() => loadClusters(projectId)}
        />
      </div>
    </div>
  )
}
