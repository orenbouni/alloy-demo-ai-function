/// <reference types="vite/client" />
import axios from 'axios'

const apiToken = (import.meta.env.VITE_API_TOKEN as string | undefined)?.trim()

export const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
  ...(apiToken ? { headers: { Authorization: `Bearer ${apiToken}` } } : {}),
})

export interface ClusterInstance {
  instance_id: string
  instance_uri: string
  instance_type: string
  state: string
  private_ip: string | null
  public_ip: string | null
}

export interface AlloyDBCluster {
  cluster_name: string
  cluster_id: string
  region: string
  state: string
  database_version: string
  primary_instance_id: string | null
  primary_instance_uri: string | null
  primary_state: string
  private_ip: string | null
  public_ip: string | null
  instances: ClusterInstance[]
  read_pools: ClusterInstance[]
}

export interface UseCaseInfo {
  id: string
  name: string
  short_name: string
  db_name: string
  primary_table: string
  lookup_table: string
  icon: string
  accent: string
  description: string
  exists_on_cluster?: boolean
}

export interface AiSubject {
  id: string
  name: string
  description: string
  accent: string
}

export interface AiFunctionMeta {
  id: string
  subject_id: string
  name: string
  short_explanation: string
  docs_anchor: string
  tagline: string
  how_it_works: string
  why_customers_care: string
  accent: string
}

export interface AiDemoItem {
  title: string
  customer_pitch: string
  viz_hint: 'table' | 'bar' | 'forecast'
  sql: string
}

export interface QueryResult {
  columns: string[]
  rows: Record<string, unknown>[]
  row_count: number
  elapsed_ms: number
  db_name: string
  total_rows?: number
  executed_instance?: string
  is_read_pool?: boolean
}

export interface IngestionStatus {
  running: boolean
  use_case_id: string | null
  db_name: string | null
  rows_per_sec: number
  session_inserted: number
  total_rows_in_db: number
  db_size_pretty: string | null
  db_size_bytes: number
  last_error: string | null
  started_at: string | null
  history: { timestamp: string; inserted: number; total_rows: number }[]
}

export interface AiCapabilities {
  db_name: string
  google_ml_integration_version: string | null
  flags: Record<string, string>
  installed_ai_functions: { name: string; args: string }[]
}

export async function fetchHealth() {
  const { data } = await api.get('/health')
  return data as {
    status: string
    default_project: string
    connected: boolean
    cluster_id: string
    instance_id: string
    ip_type: string
  }
}

export async function fetchClusters(projectId: string) {
  const { data } = await api.get('/clusters', { params: { project_id: projectId } })
  return data as { project_id: string; clusters: AlloyDBCluster[] }
}

export async function connectToCluster(payload: {
  project_id: string
  region: string
  cluster_id: string
  instance_id: string
  instance_uri: string
  ip_type: 'PUBLIC' | 'PRIVATE' | 'DIRECT'
  direct_host: string
  direct_port: number
  db_user: string
  db_password: string
  use_iam_auth: boolean
}) {
  const { data } = await api.post('/connect', payload)
  return data as {
    connected: boolean
    server_version: string
    existing_databases: string[]
    cluster_id: string
    instance_id: string
    ip_type: string
  }
}

export async function fetchUseCases() {
  const { data } = await api.get('/use-cases')
  return data as { use_cases: UseCaseInfo[]; existing_databases: string[] }
}

export async function provisionUseCase(useCaseId: string, seedCount = 40) {
  const { data } = await api.post('/use-cases/provision', {
    use_case_id: useCaseId,
    seed_count: seedCount,
  })
  return data as {
    use_case_id: string
    db_name: string
    created_db: boolean
    seeded_rows: number
    total_rows: number
    db_size_pretty: string | null
    db_size_bytes: number
    ai_extension_version: string
    ai_functions_count: number
    notes: string[]
  }
}

export async function fetchRecentRows(useCaseId: string, limit = 30) {
  const { data } = await api.get(`/use-cases/${useCaseId}/rows`, { params: { limit } })
  return data as QueryResult
}

export async function fetchAiCatalog(useCaseId: string) {
  const { data } = await api.get('/ai/catalog', { params: { use_case_id: useCaseId } })
  return data as {
    subjects: AiSubject[]
    functions: AiFunctionMeta[]
    demos: Record<string, AiDemoItem[]>
    use_case_id: string
  }
}

export async function inspectAiCapabilities(dbName: string) {
  const { data } = await api.get('/ai/inspect', { params: { db_name: dbName } })
  return data as AiCapabilities
}

export async function executeSqlQuery(
  dbName: string,
  sql: string,
  enableAiFlags = true,
  targetInstanceUri?: string | null,
) {
  const { data } = await api.post('/query', {
    db_name: dbName,
    sql,
    enable_ai_flags: enableAiFlags,
    target_instance_uri: targetInstanceUri || null,
  })
  return data as QueryResult
}

export async function createReadPool(payload: {
  project_id: string
  region: string
  cluster_id: string
  instance_id: string
  node_count: number
  cpu_count: number
  enable_public_ip: boolean
}) {
  const { data } = await api.post('/clusters/read-pool', payload)
  return data as { operation_name: string; done: boolean; instance_id: string }
}

export async function getOperationStatus(operationName: string) {
  const { data } = await api.get('/operations', { params: { name: operationName } })
  return data as { operation_name: string; done: boolean; error: unknown }
}

export async function fetchIngestionStatus() {
  const { data } = await api.get('/ingestion/status')
  return data as IngestionStatus
}

export async function startIngestion(useCaseId: string, rowsPerSec: number) {
  const { data } = await api.post('/ingestion/start', {
    use_case_id: useCaseId,
    rows_per_sec: rowsPerSec,
  })
  return data as IngestionStatus
}

export async function updateIngestionRate(rowsPerSec: number) {
  const { data } = await api.post('/ingestion/rate', { rows_per_sec: rowsPerSec })
  return data as IngestionStatus
}

export async function stopIngestion() {
  const { data } = await api.post('/ingestion/stop')
  return data as IngestionStatus
}

export async function burstInsert(useCaseId: string, count: number) {
  const { data } = await api.post('/ingestion/burst', {
    use_case_id: useCaseId,
    count,
  })
  return data as {
    inserted: number
    total_rows_in_db: number
    session_inserted: number
    db_size_pretty: string | null
    db_size_bytes: number
  }
}
