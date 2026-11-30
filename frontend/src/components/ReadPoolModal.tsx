import React, { useState, useEffect } from 'react'
import { X, Layers, Loader2, CheckCircle2, AlertTriangle } from 'lucide-react'
import type { AlloyDBCluster } from '../api'
import { createReadPool, getOperationStatus } from '../api'

interface ReadPoolModalProps {
  open: boolean
  onClose: () => void
  projectId: string
  cluster: AlloyDBCluster | null
  onCreated: () => void
}

export const ReadPoolModal: React.FC<ReadPoolModalProps> = ({
  open,
  onClose,
  projectId,
  cluster,
  onCreated,
}) => {
  const [instanceId, setInstanceId] = useState('')
  const [nodeCount, setNodeCount] = useState(1)
  const [cpuCount, setCpuCount] = useState(2)
  const [enablePublicIp, setEnablePublicIp] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [operationName, setOperationName] = useState<string | null>(null)
  const [opDone, setOpDone] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (open && cluster) {
      setInstanceId(`${cluster.cluster_id}-readpool`)
      setEnablePublicIp(Boolean(cluster.public_ip))
      setError(null)
      setOperationName(null)
      setOpDone(false)
    }
  }, [open, cluster?.cluster_id])

  // Poll LRO status while creating
  useEffect(() => {
    if (!operationName || opDone) return
    const timer = setInterval(async () => {
      try {
        const st = await getOperationStatus(operationName)
        if (st.done) {
          clearInterval(timer)
          if (st.error) {
            setError(JSON.stringify(st.error))
            setOperationName(null)
          } else {
            setOpDone(true)
            onCreated()
          }
        }
      } catch {
        // transient poll error
      }
    }, 5000)
    return () => clearInterval(timer)
  }, [operationName, opDone, onCreated])

  if (!open || !cluster) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!instanceId.trim()) return
    setSubmitting(true)
    setError(null)
    try {
      const res = await createReadPool({
        project_id: projectId,
        region: cluster.region,
        cluster_id: cluster.cluster_id,
        instance_id: instanceId.trim(),
        node_count: nodeCount,
        cpu_count: cpuCount,
        enable_public_ip: enablePublicIp,
      })
      if (res.done) {
        setOpDone(true)
        onCreated()
      } else {
        setOperationName(res.operation_name)
      }
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      setError(axiosErr?.response?.data?.detail || axiosErr?.message || 'Failed to create read pool')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 bg-zinc-950/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white dark:bg-[#0c0c0f] border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-2xl w-full max-w-md overflow-hidden">
        <div className="px-5 py-4 border-b border-zinc-200 dark:border-zinc-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-violet-500" />
            <h3 className="text-sm font-semibold text-zinc-950 dark:text-zinc-50">
              Create AlloyDB Read Pool
            </h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1 rounded-lg text-zinc-400 hover:text-zinc-700 dark:hover:text-zinc-200 hover:bg-zinc-100 dark:hover:bg-zinc-800"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          <p className="text-xs text-zinc-500 dark:text-zinc-400 leading-relaxed">
            Add a dedicated Read Pool instance to{' '}
            <span className="font-mono font-semibold text-zinc-800 dark:text-zinc-200">
              {cluster.cluster_id}
            </span>{' '}
            ({cluster.region}) so AI Query Engine queries run in isolation while the Primary
            handles heavy continuous inserts.
          </p>

          <div>
            <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
              Read Pool Instance ID
            </label>
            <input
              type="text"
              value={instanceId}
              onChange={(e) => setInstanceId(e.target.value)}
              disabled={Boolean(operationName) || opDone}
              className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-3 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-violet-500/50"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                Read Pool Nodes
              </label>
              <select
                value={nodeCount}
                onChange={(e) => setNodeCount(Number(e.target.value))}
                disabled={Boolean(operationName) || opDone}
                className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-3 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100"
              >
                {[1, 2, 3, 4].map((n) => (
                  <option key={n} value={n}>
                    {n} {n === 1 ? 'node' : 'nodes'}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-zinc-500 dark:text-zinc-400 mb-1.5">
                vCPUs per Node
              </label>
              <select
                value={cpuCount}
                onChange={(e) => setCpuCount(Number(e.target.value))}
                disabled={Boolean(operationName) || opDone}
                className="w-full bg-white dark:bg-[#09090b] border border-zinc-200 dark:border-zinc-800 rounded-lg px-3 py-2 text-sm font-mono text-zinc-950 dark:text-zinc-100"
              >
                {[2, 4, 8, 16].map((c) => (
                  <option key={c} value={c}>
                    {c} vCPU
                  </option>
                ))}
              </select>
            </div>
          </div>

          <label className="inline-flex items-center gap-2 text-xs text-zinc-600 dark:text-zinc-300 cursor-pointer">
            <input
              type="checkbox"
              checked={enablePublicIp}
              onChange={(e) => setEnablePublicIp(e.target.checked)}
              disabled={Boolean(operationName) || opDone}
              className="rounded accent-violet-500"
            />
            Enable Public IP on Read Pool (for external connectivity)
          </label>

          {operationName && !opDone && (
            <div className="bg-violet-50 dark:bg-violet-950/30 border border-violet-200 dark:border-violet-800/40 text-violet-800 dark:text-violet-300 rounded-lg p-3 text-xs flex items-start gap-2">
              <Loader2 className="w-4 h-4 animate-spin shrink-0 mt-0.5" />
              <div>
                <div className="font-semibold">Provisioning Read Pool in GCP...</div>
                <div className="opacity-80 mt-0.5">
                  AlloyDB typically takes 4–6 minutes to bring a new Read Pool online. You can close
                  this dialog and click Refresh Clusters when ready.
                </div>
              </div>
            </div>
          )}

          {opDone && (
            <div className="bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-200 dark:border-emerald-800/40 text-emerald-800 dark:text-emerald-300 rounded-lg p-3 text-xs flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>Read Pool created and ready! You can now select it in the AI Query Studio.</span>
            </div>
          )}

          {error && (
            <div className="bg-rose-50 dark:bg-rose-900/20 border border-rose-200 dark:border-rose-800/40 text-rose-800 dark:text-rose-300 rounded-lg p-3 text-xs flex items-start gap-2 font-mono break-all">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          <div className="flex items-center justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-3.5 py-2 rounded-lg text-xs font-medium border border-zinc-200 dark:border-zinc-700 text-zinc-700 dark:text-zinc-200 hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
            >
              {opDone ? 'Done' : 'Close'}
            </button>
            {!operationName && !opDone && (
              <button
                type="submit"
                disabled={submitting || !instanceId.trim()}
                className="inline-flex items-center gap-1.5 bg-violet-600 hover:bg-violet-700 disabled:opacity-50 text-white text-xs font-medium px-4 py-2 rounded-lg shadow-sm transition-colors"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" /> Creating...
                  </>
                ) : (
                  <>
                    <Layers className="w-3.5 h-3.5" /> Create Read Pool
                  </>
                )}
              </button>
            )}
          </div>
        </form>
      </div>
    </div>
  )
}
