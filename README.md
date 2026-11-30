# AlloyDB AI Query Engine Studio

An interactive customer demo workbench for **Google Cloud AlloyDB AI Query Engine** featuring live cluster discovery, 4 realistic operational databases with controllable continuous data ingestion, and 28 curated demos covering all AlloyDB AI SQL functions with customer-ready talk tracks.

## Features

- **Dynamic AlloyDB Cluster Dropdown**: Discovers clusters and primary instances across your GCP project (defaulting to your active `gcloud` project) with Public IP, Private IP, or Direct Host/Proxy connectivity and Password or IAM auth.
- **4 Realistic Use-Case Databases** (auto-created on the primary instance if not present):
  1. **Global IoT Weather Network** (`atmos_pulse_global`)
  2. **Money Transfer Fraud Detection** (`sentinel_pay_ledger`)
  3. **Live Multiplayer Gaming Telemetry** (`nexus_arena_live`)
  4. **Enterprise Security Events / SOC** (`aegis_soc_events`)
- **Continuous Data Ingestion**: Adjustable insert volume (`1–100 rows/sec`), Start/Stop toggle, burst insert buttons (`+50` / `+250`), live KPIs, and an interactive ECharts throughput chart.
- **All 7 AlloyDB AI Query Engine Functions** (`ai.if()`, `ai.rank()`, `ai.generate()`, `ai.classify()`, `ai.extract()`, `ai.summarize()`, `ai.forecast()`):
  - Tailored SQL demo queries for every use case (28 total)
  - Built-in **Customer Talk Track** cards explaining what each function does and why it matters
  - Editable SQL editor, execution latency metrics, cluster `ai.*` capabilities inspector, and automatic ECharts visualizations for `ai.classify()` and `ai.forecast()`.

## Quick Start

```bash
./start.sh
```

- **Frontend UI**: [http://localhost:5173](http://localhost:5173)
- **Backend API**: [http://localhost:8000](http://localhost:8000)

> **Note**: When connecting via the AlloyDB Python Connector (Public IP / Private IP), ensure your Application Default Credentials are fresh:
> ```bash
> gcloud auth application-default login
> ```
