import React, { useState, useRef, useEffect } from 'react'
import {
  Database,
  RefreshCw,
  Plug,
  CheckCircle2,
  AlertCircle,
  ChevronDown,
  Server,
  ShieldCheck,
  Loader2,
  KeyRound,
  Layers,
  Plus,
} from 'lucide-react'
import type { AlloyDBCluster } from '../api'

interface ClusterConnectionBarProps {
  projectId: string
  onProjectIdChange: (val: string) => void
  clusters: AlloyDBCluster[]
  loadingClusters: boolean
  onRefreshClusters: () => void
  selectedCluster: AlloyDBCluster | null
  onSelectCluster: (cluster: AlloyDBCluster) => void
  connected: boolean
  connecting: boolean
  connectionError: string | null
  serverVersion: string
  onOpenCreateReadPool: () => void
  onConnect: (params: {
    ip_type: 'PUBLIC' | 'PRIVATE' | 'DIRECT'
    direct_host: string
    direct_port: number
    db_user: string
    db_password: string
    use_iam_auth: boolean
  }) => void
}

export const ClusterConnectionBar: React.FC<ClusterConnectionBarProps> = ({
  projectId,
  onProjectIdChange,
  clusters,
  loadingClusters,
  onRefreshClusters,
  selectedCluster,
  onSelectCluster,
  connected,
  connecting,
  connectionError,
  serverVersion,
  onOpenCreateReadPool,
  onConnect,
}) => {
  const [dropdownOpen, setDropdownOpen] = useState(false)
  const [ipType, setIpType] = useState<'PUBLIC' | 'PRIVATE' | 'DIRECT'>('PUBLIC')
  const [directHost, setDirectHost] = useState('127.0.0.1')
  const [directPort, setDirectPort] = useState(5432)
  const [dbUser, setDbUser] = useState('postgres')
  const [dbPassword, setDbPassword] = useState('')
  const [useIamAuth, setUseIamAuth] = useState(false)
  const [showAuthFields, setShowAuthFields] = useState(true)
  const dropdownRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setDropdownOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  useEffect(() => {
    if (selectedCluster) {
      if (selectedCluster.public_ip) {
        setIpType('PUBLIC')
      } else if (selectedCluster.private_ip) {
        setIpType('PRIVATE')
      }
    }
  }, [selectedCluster?.cluster_name])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onConnect({
      ip_type: ipType,
      direct_host: directHost,
      direct_port: directPort,
      db_user: dbUser,
      db_password: dbPassword,
      use_iam_auth: useIamAuth,
    })
  }

  return (
    <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl p-5 shadow-sm transition-colors">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-600 dark:text-blue-400 shrink-0">
            <Server className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50 tracking-tight">
                1. AlloyDB Cluster Connection
              </h2>
              {connected ? (
                <span className="inline-flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Connected
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400">
                  Not Connected
                </span>
              )}
            </div>
            <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">
              {connected && serverVersion
                ? serverVersion.split(' on ')[0]
                : 'Select an AlloyDB cluster from your GCP project to connect to its Primary instance.'}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 self-start lg:self-auto">
          {selectedCluster &&
            (selectedCluster.read_pools && selectedCluster.read_pools.length > 0 ? (
              <span className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1 rounded-lg bg-violet-50 text-violet-700 dark:bg-violet-950/50 dark:text-violet-300 border border-violet-200 dark:border-violet-800/50">
                <Layers className="w-3.5 h-3.5" />
                Read Pool: {selectedCluster.read_pools[0].instance_id} (
                {selectedCluster.read_pools[0].state})
              </span>
            ) : (
              <button
                type="button"
                onClick={onOpenCreateReadPool}
                className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-lg bg-violet-50 hover:bg-violet-100 text-violet-700 dark:bg-violet-950/40 dark:hover:bg-violet-900/50 dark:text-violet-300 border border-violet-200 dark:border-violet-800/50 transition-colors"
              >
                <Plus className="w-3.5 h-3.5" /> Create Read Pool
              </button>
            ))}

          <button
            type="button"
            onClick={() => setShowAuthFields((v) => !v)}
            className="text-xs font-medium text-blue-600 dark:text-blue-400 hover:bg-blue-50 dark:hover:bg-blue-950/50 px-3 py-1.5 rounded-lg transition-colors"
          >
            {showAuthFields ? 'Hide Credentials' : 'Configure Connection'}
          </button>
        </div>
      </div>

      {/* Project & Cluster Dropdown Row */}
      <form onSubmit={handleSubmit} className="mt-4 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
          {/* GCP Project */}
          <div className="md:col-span-3">
            <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
              GCP Project ID
            </label>
            <div className="flex gap-1.5">
              <input
                type="text"
                value={projectId}
                onChange={(e) => onProjectIdChange(e.target.value)}
                placeholder="my-db-demos"
                className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-3 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 transition-all"
              />
              <button
                type="button"
                onClick={onRefreshClusters}
                disabled={loadingClusters}
                title="Refresh clusters"
                className="px-2.5 py-2 rounded-lg bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 text-zinc-600 dark:text-zinc-300 hover:bg-zinc-50 dark:hover:bg-zinc-800 disabled:opacity-50 transition-colors"
              >
                <RefreshCw className={`w-4 h-4 ${loadingClusters ? 'animate-spin' : ''}`} />
              </button>
            </div>
          </div>

          {/* Cluster Dropdown (relative z-30) */}
          <div className="md:col-span-6 relative z-30" ref={dropdownRef}>
            <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
              AlloyDB Cluster (Primary Instance)
            </label>
            <button
              type="button"
              onClick={() => setDropdownOpen((o) => !o)}
              disabled={loadingClusters}
              className="w-full flex items-center justify-between gap-2 bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700 rounded-lg px-3 py-2 text-sm text-left transition-all"
            >
              {selectedCluster ? (
                <div className="flex items-center gap-2 min-w-0">
                  <span
                    className={`w-2 h-2 rounded-full shrink-0 ${
                      selectedCluster.primary_state === 'READY'
                        ? 'bg-emerald-500'
                        : 'bg-amber-500'
                    }`}
                  />
                  <span className="font-semibold text-zinc-950 dark:text-zinc-100 truncate">
                    {selectedCluster.cluster_id}
                  </span>
                  <span className="text-xs font-mono text-zinc-500 dark:text-zinc-400 shrink-0">
                    ({selectedCluster.region})
                  </span>
                  <span className="hidden sm:inline text-xs font-mono px-1.5 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-300 shrink-0">
                    {selectedCluster.primary_instance_id || 'no primary'}
                  </span>
                </div>
              ) : (
                <span className="text-zinc-500 dark:text-zinc-400">
                  {loadingClusters
                    ? 'Discovering AlloyDB clusters...'
                    : clusters.length === 0
                    ? 'No clusters found — use Direct Host or change project'
                    : 'Choose an AlloyDB cluster...'}
                </span>
              )}
              <ChevronDown
                className={`w-4 h-4 text-zinc-400 shrink-0 transition-transform ${
                  dropdownOpen ? 'rotate-180' : ''
                }`}
              />
            </button>

            {dropdownOpen && (
              <div className="absolute left-0 right-0 mt-1.5 bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-xl py-1.5 max-h-72 overflow-y-auto z-50">
                {clusters.length === 0 ? (
                  <div className="px-3.5 py-3 text-xs text-zinc-500 dark:text-zinc-400">
                    No AlloyDB clusters returned for project <span className="font-mono">{projectId}</span>.
                  </div>
                ) : (
                  clusters.map((c) => {
                    const isSelected = selectedCluster?.cluster_name === c.cluster_name
                    return (
                      <button
                        key={c.cluster_name}
                        type="button"
                        onClick={() => {
                          onSelectCluster(c)
                          setDropdownOpen(false)
                        }}
                        className={`w-full px-3.5 py-2.5 text-left flex items-center justify-between gap-3 transition-colors ${
                          isSelected
                            ? 'bg-blue-50 dark:bg-blue-950/50'
                            : 'hover:bg-zinc-50 dark:hover:bg-zinc-800/70'
                        }`}
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-2">
                            <span
                              className={`w-2 h-2 rounded-full shrink-0 ${
                                c.primary_state === 'READY' ? 'bg-emerald-500' : 'bg-amber-500'
                              }`}
                            />
                            <span className="text-sm font-semibold text-zinc-950 dark:text-zinc-100 truncate">
                              {c.cluster_id}
                            </span>
                            <span className="text-xs font-mono text-zinc-500 dark:text-zinc-400">
                              {c.region}
                            </span>
                          </div>
                          <div className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5 font-mono truncate">
                            Primary: {c.primary_instance_id || 'none'} • Public:{' '}
                            {c.public_ip || 'none'} • Private: {c.private_ip || 'none'}
                          </div>
                        </div>
                        <span
                          className={`text-[11px] font-medium px-2 py-0.5 rounded-full shrink-0 ${
                            c.primary_state === 'READY'
                              ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400'
                              : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
                          }`}
                        >
                          {c.primary_state}
                        </span>
                      </button>
                    )
                  })
                )}
              </div>
            )}
          </div>

          {/* IP Mode */}
          <div className="md:col-span-3">
            <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
              Connection Path
            </label>
            <div className="grid grid-cols-3 bg-zinc-100 dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 p-0.5 rounded-lg">
              {(['PUBLIC', 'PRIVATE', 'DIRECT'] as const).map((mode) => (
                <button
                  key={mode}
                  type="button"
                  onClick={() => setIpType(mode)}
                  className={`text-xs font-medium py-1.5 rounded-md transition-all ${
                    ipType === mode
                      ? 'bg-white dark:bg-zinc-800 text-blue-600 dark:text-blue-400 shadow-sm'
                      : 'text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-200'
                  }`}
                >
                  {mode === 'PUBLIC' ? 'Public IP' : mode === 'PRIVATE' ? 'Private IP' : 'Direct'}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Credentials Row */}
        {showAuthFields && (
          <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end pt-3 border-t border-zinc-100 dark:border-zinc-800/80">
            {ipType === 'DIRECT' && (
              <>
                <div className="md:col-span-3">
                  <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                    Host / Proxy IP
                  </label>
                  <input
                    type="text"
                    value={directHost}
                    onChange={(e) => setDirectHost(e.target.value)}
                    placeholder="127.0.0.1"
                    className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-3 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                  />
                </div>
                <div className="md:col-span-1">
                  <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                    Port
                  </label>
                  <input
                    type="number"
                    value={directPort}
                    onChange={(e) => setDirectPort(Number(e.target.value))}
                    className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-2.5 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                  />
                </div>
              </>
            )}

            <div className={ipType === 'DIRECT' ? 'md:col-span-3' : 'md:col-span-3'}>
              <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                Database User
              </label>
              <input
                type="text"
                value={dbUser}
                onChange={(e) => setDbUser(e.target.value)}
                placeholder="postgres"
                className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-3 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
              />
            </div>

            <div className={ipType === 'DIRECT' ? 'md:col-span-3' : 'md:col-span-4'}>
              <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                Password {useIamAuth && '(Disabled for IAM Auth)'}
              </label>
              <div className="relative">
                <KeyRound className="w-3.5 h-3.5 text-zinc-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="password"
                  value={dbPassword}
                  onChange={(e) => setDbPassword(e.target.value)}
                  disabled={useIamAuth}
                  placeholder={useIamAuth ? 'Using ADC IAM Token' : 'Enter AlloyDB password'}
                  className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg pl-8 pr-3 py-2 text-sm text-zinc-950 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500/50 disabled:opacity-50"
                />
              </div>
            </div>

            {ipType !== 'DIRECT' && (
              <div className="md:col-span-2 flex items-center pb-2">
                <label className="inline-flex items-center gap-2 text-xs text-zinc-600 dark:text-zinc-300 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={useIamAuth}
                    onChange={(e) => setUseIamAuth(e.target.checked)}
                    className="rounded border-zinc-300 dark:border-zinc-700 accent-blue-500"
                  />
                  <ShieldCheck className="w-3.5 h-3.5 text-blue-500" />
                  IAM Auth
                </label>
              </div>
            )}

            <div className={ipType === 'DIRECT' ? 'md:col-span-2' : 'md:col-span-3'}>
              <button
                type="submit"
                disabled={connecting || (ipType !== 'DIRECT' && !selectedCluster?.primary_instance_uri)}
                className="w-full inline-flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium text-sm px-4 py-2 rounded-lg shadow-sm transition-colors"
              >
                {connecting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" /> Connecting...
                  </>
                ) : (
                  <>
                    <Plug className="w-4 h-4" /> {connected ? 'Reconnect' : 'Connect'}
                  </>
                )}
              </button>
            </div>
          </div>
        )}

        {connectionError && (
          <div className="bg-rose-50 dark:bg-rose-900/20 border border-rose-200 dark:border-rose-800/40 text-rose-800 dark:text-rose-300 rounded-lg p-3.5 flex items-start gap-2.5 text-xs">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <div className="font-mono break-all">{connectionError}</div>
          </div>
        )}
      </form>
    </div>
  )
}
