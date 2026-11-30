# AlloyDB AI Query Engine Studio

An interactive customer demo workbench for **Google Cloud AlloyDB AI Query Engine**, featuring live GCP cluster discovery, read-pool provisioning and query offloading, 4 realistic operational databases with high-throughput continuous data ingestion, and **80 curated SQL demos** covering **10 AlloyDB AI SQL functions** with customer-ready talk tracks.

---

## Architecture & Data Lineage

### System Architecture Flow

```mermaid
flowchart TB
    subgraph Client["Frontend (React 19 + TypeScript + Vite :5173)"]
        UI_Bar["ClusterConnectionBar.tsx<br/>Project, Cluster & Auth Selector"]
        UI_RP["ReadPoolModal.tsx<br/>Provision Read Pool"]
        UI_UC["UseCaseControlPanel.tsx<br/>DB Provisioning & Ingestion Controls"]
        UI_KPI["LiveMetricsRow.tsx<br/>Throughput & DB Size (ECharts)"]
        UI_AI["AiFunctionStudio.tsx<br/>80 Curated Demos, SQL Editor & Viz"]
        UI_Tbl["DataExplorerTable.tsx<br/>Live Recent Rows Inspector"]
        API_Client["api.ts (Axios Client)"]

        UI_Bar --> API_Client
        UI_RP --> API_Client
        UI_UC --> API_Client
        UI_KPI --> API_Client
        UI_AI --> API_Client
        UI_Tbl --> API_Client
    end

    subgraph Backend["Backend (FastAPI + Uvicorn :8000)"]
        FastAPI["main.py<br/>REST Endpoints & CORS"]
        Mgr["alloydb_manager.py<br/>AlloyDBManager Singleton"]
        UC["use_cases.py<br/>4 Schemas & Synthetic Row Generator"]
        Demos["ai_demos.py<br/>4 Subjects, 10 AI Functions, 80 Demos"]
        IngestLoop["Async Background Loop<br/>PostgreSQL COPY FROM STDIN (CSV)"]

        FastAPI --> Mgr
        FastAPI --> Demos
        Mgr --> UC
        Mgr --> IngestLoop
    end

    subgraph GCP["Google Cloud Platform"]
        ADC["Auth Layer<br/>ADC / gcloud Access Token"]
        RestAPI["AlloyDB Admin REST API<br/>(alloydb.googleapis.com/v1)"]
        Connector["AlloyDB Python Connector<br/>(Public IP / Private IP / Direct pg8000)"]

        subgraph Cluster["AlloyDB for PostgreSQL Cluster"]
            Primary[("Primary Instance<br/>DDL, COPY Ingestion & Read/Write")]
            ReadPool[("Read Pool Instance (Optional)<br/>Offloaded AI & Analytical Queries")]
            ML_Ext["google_ml_integration Extension<br/>ai.* Query Engine Functions"]

            Primary -.->|"Storage Replication"| ReadPool
            Primary --- ML_Ext
            ReadPool --- ML_Ext
        end

        VertexAI["Vertex AI Models<br/>Gemini & text-embedding-005 / gemini-embedding-2"]
        ML_Ext -->|"In-Database Inference"| VertexAI
    end

    API_Client -->|"Vite Proxy /api/*"| FastAPI
    Mgr -->|"Discover Clusters & Create Read Pools"| RestAPI
    ADC -.->|"Bearer Token"| RestAPI
    ADC -.->|"IAM / mTLS Auth"| Connector
    Mgr --> Connector
    IngestLoop -->|"High-Throughput Writes"| Connector
    Connector -->|"Writes, Provisioning & Default Queries"| Primary
    Connector -->|"target_instance_uri Offload"| ReadPool
```

### End-to-End Request & Data Lineage

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant FE as React Frontend (:5173)
    participant BE as FastAPI Backend (:8000)
    participant Admin as AlloyDB Admin REST API
    participant DB as AlloyDB (Primary / Read Pool)
    participant VAI as Vertex AI (Gemini / Embeddings)

    Note over User,Admin: 1. Cluster Discovery & Connection
    User->>FE: Enter GCP Project ID & click Discover
    FE->>BE: GET /api/clusters?project_id=...
    BE->>Admin: List clusters & instances (ADC / gcloud token)
    Admin-->>BE: Primary & Read Pool metadata
    BE-->>FE: Populated cluster dropdown
    User->>FE: Select cluster, IP type & auth → Connect
    FE->>BE: POST /api/connect
    BE->>DB: SELECT version() & list databases (pg8000)
    DB-->>BE: Server version & existing DBs
    BE-->>FE: Connected state

    Note over User,DB: 2. Database Provisioning & Continuous Ingestion
    User->>FE: Select Use Case → Provision & Seed
    FE->>BE: POST /api/use-cases/provision
    BE->>DB: CREATE DATABASE, enable google_ml_integration,<br/>CREATE TABLE/INDEX, seed lookup & initial rows
    User->>FE: Start Continuous Ingestion (1–5,000 rows/sec) or Burst
    FE->>BE: POST /api/ingestion/start (or /burst)
    loop Every ~1 second while running
        BE->>BE: use_cases.generate_batch_rows() → CSV buffer
        BE->>DB: COPY <table> FROM STDIN WITH (FORMAT csv)
    end
    FE->>BE: Poll GET /api/ingestion/status
    BE-->>FE: Throughput history, total rows, DB size → ECharts

    Note over User,VAI: 3. In-Database AI Query Execution
    User->>FE: Pick AI Function & Demo (optionally select Read Pool) → Run
    FE->>BE: POST /api/query (db_name, sql, target_instance_uri)
    BE->>DB: SET google_ml_integration.enable_ai_query_engine = 'on'<br/>Execute ai.* SQL query
    DB->>VAI: Invoke Gemini / Embedding model inside SQL engine
    VAI-->>DB: Structured / generated / ranked / embedded results
    DB-->>BE: Query rows + latency (ms)
    BE-->>FE: JSON payload → Results Table & ECharts Visualizations
```

---

## Codebase Structure

```text
alloy-demo-ai-function/
├── start.sh                                  # Launches FastAPI (uvicorn) and Vite dev server concurrently
├── README.md
├── backend/                                  # Python 3.12+ / FastAPI backend (managed with uv)
│   ├── pyproject.toml                        # Dependencies (fastapi, alloydb-connector, pg8000, google-auth, etc.)
│   ├── uv.lock
│   ├── main.py                               # FastAPI application, Pydantic schemas, and REST route handlers
│   ├── alloydb_manager.py                    # Core AlloyDBManager: GCP auth, REST discovery, pg8000 pooling,
│   │                                         #   DB provisioning, COPY ingestion loop, and AI query execution
│   ├── use_cases.py                          # 4 domain DDL schemas, lookup seed data, and synthetic batch generators
│   └── ai_demos.py                           # 4 AI subjects, 10 ai.* function definitions, and 80 SQL demo queries
└── frontend/                                 # React 19 / TypeScript / Vite / Tailwind CSS v4 frontend
    ├── package.json
    ├── vite.config.ts                        # Dev server on :5173 with /api proxy to http://127.0.0.1:8000
    ├── index.html
    └── src/
        ├── main.tsx                          # React root bootstrap
        ├── App.tsx                           # Top-level state orchestration, polling, and workspace layout
        ├── api.ts                            # Typed Axios client and TypeScript interfaces for all API endpoints
        ├── index.css                         # Tailwind CSS v4 styles
        └── components/
            ├── ClusterConnectionBar.tsx      # GCP project lookup, cluster/IP/auth selector, Read Pool badge
            ├── ReadPoolModal.tsx             # Modal to create an AlloyDB Read Pool & poll LRO operation status
            ├── UseCaseControlPanel.tsx       # Use-case switcher, DB provisioner, ingestion rate & burst controls
            ├── LiveMetricsRow.tsx            # Live KPI cards & ECharts ingestion throughput chart
            ├── AiFunctionStudio.tsx          # Subject/function picker, Customer Talk Track, SQL editor,
            │                                 #   Read Pool query router, capability inspector & ECharts output
            └── DataExplorerTable.tsx         # Live preview of the most recent ingested rows
```

### Key Code Details

#### Backend (`backend/`)
- **`main.py`**: Exposes the FastAPI REST API under `/api/*`, runs blocking database/HTTP calls on worker threads via `asyncio.to_thread`, manages graceful shutdown of the background ingestion task via FastAPI `lifespan`, and returns actionable troubleshooting hints if `google_ml_integration` flags or Vertex AI IAM permissions are missing.
- **`alloydb_manager.py`**: Implements the singleton `AlloyDBManager` class:
  - **Authentication**: Uses Application Default Credentials (`google.auth.default`) with automatic fallback to `gcloud auth print-access-token`.
  - **Connectivity**: Supports AlloyDB Python Connector (`PUBLIC` or `PRIVATE` IP with password or IAM auth) as well as `DIRECT` host/port connections (e.g., via AlloyDB Auth Proxy).
  - **High-Throughput Ingestion**: Streams synthetically generated batches into PostgreSQL using `COPY <table> FROM STDIN WITH (FORMAT csv)` via `pg8000` for sustained throughput up to 5,000 rows/sec, tracking rolling 40-tick history and `pg_database_size`.
  - **AI Query Execution & Read-Pool Offloading**: Automatically enables session-level `google_ml_integration.*` flags (`enable_ai_query_engine`, `enable_preview_ai_functions`, `enable_ai_function_acceleration`) and routes queries to either the Primary instance or a selected Read Pool via `target_instance_uri`.
- **`use_cases.py`**: Defines DDL schemas, indexed timestamps/foreign keys, lookup table seed records, and realistic synthetic telemetry/text generators for each of the 4 operational domains.
- **`ai_demos.py`**: Catalogs 4 AI subject areas, 10 `ai.*` functions (with `how_it_works` and `why_customers_care` talk tracks), and 80 subquery-bounded SQL demos (`4 use cases × 10 functions × 2 examples`) with visualization hints (`table`, `bar`, `forecast`).

#### Frontend (`frontend/`)
- **`App.tsx` & `api.ts`**: Manages cluster connection state, active use case, ingestion status polling, and typed Axios calls proxied through Vite (`/api` → `http://127.0.0.1:8000`).
- **Interactive Visualizations**: Uses **Apache ECharts** (`echarts-for-react`) for real-time ingestion throughput charts in `LiveMetricsRow.tsx` and automatic chart rendering of AI query outputs in `AiFunctionStudio.tsx`.

---

## Operational Use-Case Databases

Each database is automatically created, indexed, configured with `google_ml_integration`, and seeded on your primary AlloyDB instance when provisioned from the UI:

| Use Case | Database Name | Lookup Table | Primary Event Table | Domain Focus |
| :--- | :--- | :--- | :--- | :--- |
| **Global IoT Weather Network** | `atmos_pulse_global` | `weather_stations` | `weather_telemetry` | Atmospheric sensors, extreme weather anomalies, and station field reports |
| **Money Transfer Fraud Detection** | `sentinel_pay_ledger` | `accounts` | `money_transfers` | Domestic/cross-border ledger, structuring, mule rings, and payment memos |
| **Live Multiplayer Gaming Telemetry** | `nexus_arena_live` | `players` | `match_events` | Match performance, latency spikes, anti-cheat anomalies, and chat moderation |
| **Enterprise Security Events (SOC)** | `aegis_soc_events` | `org_assets` | `security_events` | SIEM telemetry, identity anomalies, endpoint detections, and cloud audit logs |

---

## AlloyDB AI Query Engine Functions Covered

The studio organizes **10 AlloyDB AI SQL functions** into **4 subject areas** (2 curated SQL examples per function for every use case = **80 demos**):

| Subject Area | Functions | Capabilities Demonstrated |
| :--- | :--- | :--- |
| **Cognitive Filtering & Ranking** | `ai.if()`, `ai.rank()` | Natural-language boolean filtering in `WHERE` clauses and semantic reranking in `ORDER BY` |
| **Text Generation & Summarization** | `ai.generate()`, `ai.summarize()`, `ai.agg_summarize()` | Automated playbooks/advisories, single-row condensation, and `GROUP BY` multi-row rollups |
| **Classification, Sentiment & Extraction** | `ai.classify()`, `ai.extract()`, `ai.analyze_sentiment()` | Smart-batched categorization, schema-guided JSON extraction, and emotional tone scoring |
| **Vector Embeddings & Semantic Search** | `ai.embedding()`, `ai.text_embedding()` | 768d `text-embedding-005` and next-gen `gemini-embedding-2` vectors with `pgvector` cosine similarity (`<=>`) |

---

## REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Backend health check, default GCP project, and current connection summary |
| `GET` | `/api/clusters?project_id=...` | Discovers AlloyDB clusters, primary instances, and read pools via GCP REST API |
| `POST` | `/api/clusters/read-pool` | Creates a new AlloyDB Read Pool instance (returns LRO operation name) |
| `GET` | `/api/operations?name=...` | Polls a GCP AlloyDB long-running operation until completion |
| `POST` | `/api/connect` | Tests and saves connection settings (`PUBLIC`, `PRIVATE`, or `DIRECT`; password or IAM auth) |
| `GET` | `/api/use-cases` | Lists the 4 use cases and checks which databases already exist on the cluster |
| `POST` | `/api/use-cases/provision` | Creates DB, enables `google_ml_integration`, applies schema DDL, and seeds initial rows |
| `GET` | `/api/use-cases/{use_case_id}/rows` | Fetches the latest ingested rows from the use case's primary table |
| `GET` | `/api/ai/catalog?use_case_id=...` | Returns subjects, AI function metadata, talk tracks, and curated SQL demos |
| `GET` | `/api/ai/inspect?db_name=...` | Inspects `google_ml_integration` version, active database flags, and installed `ai.*` functions |
| `POST` | `/api/query` | Executes SQL (with optional AI session flags and Read Pool `target_instance_uri` routing) |
| `GET` | `/api/ingestion/status` | Returns current ingestion state, throughput history, total rows, and DB size |
| `POST` | `/api/ingestion/start` | Starts continuous `COPY FROM STDIN` ingestion at `1–5,000 rows/sec` |
| `POST` | `/api/ingestion/rate` | Dynamically updates the target `rows_per_sec` while ingestion is running |
| `POST` | `/api/ingestion/stop` | Stops the background ingestion loop and refreshes DB size |
| `POST` | `/api/ingestion/burst` | Executes an immediate single-shot batch insert (`1–5,000` rows) |

---

## Prerequisites & Quick Start

### Prerequisites
1. **Python 3.12+** (with `uv` or virtual environment in `backend/.venv`) and **Node.js 18+** (`npm`).
2. **Google Cloud Authentication**: Ensure Application Default Credentials are fresh:
   ```bash
   gcloud auth application-default login
   ```
3. **AlloyDB Cluster Configuration**:
   - `google_ml_integration` extension >= 1.6 and Vertex AI API enabled.
   - AlloyDB cluster service account granted `roles/aiplatform.user`.
   - Instance flag enabled:
     ```bash
     gcloud alloydb instances update <INSTANCE> \
       --database-flags google_ml_integration.enable_ai_query_engine=on \
       --region=<REGION> --cluster=<CLUSTER>
     ```

### First-Time Setup (if dependencies are not yet installed)

```bash
# Backend
cd backend && uv sync

# Frontend
cd ../frontend && npm install
```

### Run the App

```bash
./start.sh
```

- **Frontend UI**: [http://localhost:5173](http://localhost:5173)
- **Backend API**: [http://localhost:8000](http://localhost:8000) (OpenAPI docs at `/docs`)
