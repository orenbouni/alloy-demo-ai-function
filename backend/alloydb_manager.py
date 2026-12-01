from __future__ import annotations

import asyncio
import csv
import io
import json
import os
import ssl
import subprocess
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

import google.auth
import google.auth.transport.requests
import google.oauth2.credentials
import pg8000.dbapi
import requests
from google.cloud.alloydb.connector import Connector, IPTypes

from use_cases import USE_CASES, generate_batch_rows, get_seed_lookup_inserts


def _json_safe(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (int, float, bool, str)):
        return value
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (bytes, bytearray, memoryview)):
        return bytes(value).decode("utf-8", errors="replace")
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    return str(value)


def detect_default_project() -> str:
    env_proj = os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("GCP_PROJECT")
    if env_proj:
        return env_proj
    try:
        _, project = google.auth.default()
        if project:
            return project
    except Exception:
        pass
    try:
        out = subprocess.check_output(
            ["gcloud", "config", "get-value", "project"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
        ).strip()
        if out and out != "(unset)":
            return out
    except Exception:
        pass
    return "my-db-demos"


@dataclass
class ConnectionConfig:
    project_id: str = ""
    region: str = ""
    cluster_id: str = ""
    instance_id: str = ""
    instance_uri: str = ""
    ip_type: str = "PUBLIC"  # PUBLIC | PRIVATE | DIRECT
    direct_host: str = "127.0.0.1"
    direct_port: int = 5432
    db_user: str = "postgres"
    db_password: str = ""
    use_iam_auth: bool = False
    connected: bool = False
    server_version: str = ""
    ai_extension_version: str = ""


@dataclass
class IngestionState:
    running: bool = False
    use_case_id: str | None = None
    db_name: str | None = None
    rows_per_sec: int = 250
    session_inserted: int = 0
    total_rows_in_db: int = 0
    db_size_pretty: str | None = None
    db_size_bytes: int = 0
    last_error: str | None = None
    started_at: str | None = None
    history: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=40))


class AlloyDBManager:
    def __init__(self) -> None:
        self.config = ConnectionConfig(project_id=detect_default_project())
        self.ingestion = IngestionState()
        self._connector: Connector | None = None
        self._ingest_task: asyncio.Task[None] | None = None

    def _load_fresh_credentials(self) -> Any:
        try:
            creds, _ = google.auth.default(
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )
            creds.refresh(google.auth.transport.requests.Request())
            if creds.token:
                return creds
        except Exception:
            pass
        token = subprocess.check_output(
            ["gcloud", "auth", "print-access-token"],
            stderr=subprocess.PIPE,
            text=True,
            timeout=10,
        ).strip()
        if not token:
            raise RuntimeError(
                "No valid GCP credentials found. Run `gcloud auth application-default login`."
            )
        return google.oauth2.credentials.Credentials(token=token)

    def _get_connector(self, force_refresh: bool = False) -> Connector:
        if force_refresh and self._connector is not None:
            try:
                self._connector.close()
            except Exception:
                pass
            self._connector = None
        if self._connector is None:
            creds = self._load_fresh_credentials()
            self._connector = Connector(credentials=creds)
        return self._connector

    def close(self) -> None:
        if self._connector is not None:
            try:
                self._connector.close()
            except Exception:
                pass
            self._connector = None

    # ------------------------------------------------------------------
    # Cluster Discovery (REST API via ADC with gcloud token fallback)
    # ------------------------------------------------------------------
    def _get_gcp_access_token(self) -> str:
        try:
            creds, _ = google.auth.default(
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )
            creds.refresh(google.auth.transport.requests.Request())
            if creds.token:
                return str(creds.token)
        except Exception:
            pass
        token = subprocess.check_output(
            ["gcloud", "auth", "print-access-token"],
            stderr=subprocess.PIPE,
            text=True,
            timeout=10,
        ).strip()
        if not token:
            raise RuntimeError(
                "No valid GCP token found. Run `gcloud auth application-default login`."
            )
        return token

    def list_clusters(self, project_id: str) -> list[dict[str, Any]]:
        token = self._get_gcp_access_token()
        headers = {"Authorization": f"Bearer {token}"}

        clusters_url = f"https://alloydb.googleapis.com/v1/projects/{project_id}/locations/-/clusters"
        resp_c = requests.get(clusters_url, headers=headers, timeout=15)
        if resp_c.status_code != 200:
            raise RuntimeError(f"AlloyDB API {resp_c.status_code}: {resp_c.text[:300]}")
        clusters_data = resp_c.json().get("clusters", [])

        clusters_map: dict[str, dict[str, Any]] = {}
        for cluster in clusters_data:
            name = cluster.get("name", "")
            parts = name.split("/")
            region = parts[3] if len(parts) > 5 else ""
            cluster_id = parts[5] if len(parts) > 5 else name
            clusters_map[name] = {
                "cluster_name": name,
                "cluster_id": cluster_id,
                "region": region,
                "state": cluster.get("state", "UNKNOWN"),
                "database_version": cluster.get("databaseVersion", "POSTGRES"),
                "primary_instance_id": None,
                "primary_instance_uri": None,
                "primary_state": "UNKNOWN",
                "private_ip": None,
                "public_ip": None,
                "instances": [],
                "read_pools": [],
            }

        inst_url = f"https://alloydb.googleapis.com/v1/projects/{project_id}/locations/-/clusters/-/instances"
        resp_i = requests.get(inst_url, headers=headers, timeout=15)
        if resp_i.status_code == 200:
            for inst in resp_i.json().get("instances", []):
                name = inst.get("name", "")
                parts = name.split("/")
                cluster_path = "/".join(parts[:6])
                inst_id = parts[7] if len(parts) > 7 else name
                inst_type = inst.get("instanceType", "UNKNOWN")
                inst_state = inst.get("state", "UNKNOWN")
                inst_info = {
                    "instance_id": inst_id,
                    "instance_uri": name,
                    "instance_type": inst_type,
                    "state": inst_state,
                    "private_ip": inst.get("ipAddress") or None,
                    "public_ip": inst.get("publicIpAddress") or None,
                }
                if cluster_path in clusters_map:
                    clusters_map[cluster_path]["instances"].append(inst_info)
                    if inst_type == "PRIMARY":
                        clusters_map[cluster_path]["primary_instance_id"] = inst_id
                        clusters_map[cluster_path]["primary_instance_uri"] = name
                        clusters_map[cluster_path]["primary_state"] = inst_state
                        clusters_map[cluster_path]["private_ip"] = inst.get("ipAddress") or None
                        clusters_map[cluster_path]["public_ip"] = inst.get("publicIpAddress") or None
                    elif inst_type == "READ_POOL":
                        clusters_map[cluster_path]["read_pools"].append(inst_info)

        result = list(clusters_map.values())
        result.sort(key=lambda c: (0 if c["primary_state"] == "READY" else 1, c["cluster_id"]))
        return result

    def create_read_pool(
        self,
        project_id: str,
        region: str,
        cluster_id: str,
        instance_id: str,
        node_count: int = 1,
        cpu_count: int = 2,
        enable_public_ip: bool = True,
    ) -> dict[str, Any]:
        token = self._get_gcp_access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        url = (
            f"https://alloydb.googleapis.com/v1/projects/{project_id}"
            f"/locations/{region}/clusters/{cluster_id}/instances"
        )
        body: dict[str, Any] = {
            "instanceType": "READ_POOL",
            "machineConfig": {"cpuCount": int(cpu_count)},
            "readPoolConfig": {"nodeCount": max(1, min(int(node_count), 20))},
        }
        if enable_public_ip:
            body["networkConfig"] = {"enablePublicIp": True}

        resp = requests.post(
            url,
            params={"instanceId": instance_id},
            headers=headers,
            json=body,
            timeout=30,
        )
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"AlloyDB Create Read Pool failed ({resp.status_code}): {resp.text[:400]}")
        op = resp.json()
        return {
            "operation_name": op.get("name"),
            "done": bool(op.get("done", False)),
            "instance_id": instance_id,
        }

    def get_operation_status(self, operation_name: str) -> dict[str, Any]:
        token = self._get_gcp_access_token()
        headers = {"Authorization": f"Bearer {token}"}
        url = f"https://alloydb.googleapis.com/v1/{operation_name}"
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code != 200:
            raise RuntimeError(f"Operation check failed ({resp.status_code}): {resp.text[:300]}")
        op = resp.json()
        return {
            "operation_name": op.get("name"),
            "done": bool(op.get("done", False)),
            "error": op.get("error"),
        }

    # ------------------------------------------------------------------
    # Low-level Connection
    # ------------------------------------------------------------------
    def _open_connection(
        self, database: str = "postgres", instance_uri: str | None = None
    ) -> pg8000.dbapi.Connection:
        cfg = self.config
        if cfg.ip_type == "DIRECT" and not instance_uri:
            ssl_ctx: ssl.SSLContext | None = None
            if cfg.direct_host not in ("127.0.0.1", "localhost"):
                ssl_ctx = ssl.create_default_context()
                ssl_ctx.check_hostname = False
                ssl_ctx.verify_mode = ssl.CERT_NONE
            return pg8000.dbapi.connect(
                host=cfg.direct_host,
                port=cfg.direct_port,
                user=cfg.db_user,
                password=cfg.db_password,
                database=database,
                ssl_context=ssl_ctx,
                timeout=15,
            )

        target_uri = instance_uri or cfg.instance_uri
        if not target_uri:
            raise ValueError("No AlloyDB instance selected.")

        connector = self._get_connector()
        ip_enum = IPTypes.PRIVATE if cfg.ip_type == "PRIVATE" else IPTypes.PUBLIC
        kwargs: dict[str, Any] = {
            "user": cfg.db_user,
            "db": database,
            "ip_type": ip_enum,
            "enable_iam_auth": cfg.use_iam_auth,
            "password": "" if cfg.use_iam_auth else cfg.db_password,
        }
        return connector.connect(target_uri, "pg8000", **kwargs)

    def test_and_set_connection(self, payload: dict[str, Any]) -> dict[str, Any]:
        # Stop any active ingestion if switching cluster
        self.stop_ingestion_sync()
        # Reset connector so newly refreshed ADC/gcloud credentials are picked up immediately
        self.close()

        self.config = ConnectionConfig(
            project_id=payload.get("project_id", self.config.project_id),
            region=payload.get("region", ""),
            cluster_id=payload.get("cluster_id", ""),
            instance_id=payload.get("instance_id", ""),
            instance_uri=payload.get("instance_uri", ""),
            ip_type=payload.get("ip_type", "PUBLIC"),
            direct_host=payload.get("direct_host", "127.0.0.1"),
            direct_port=int(payload.get("direct_port", 5432)),
            db_user=payload.get("db_user", "postgres"),
            db_password=payload.get("db_password", ""),
            use_iam_auth=bool(payload.get("use_iam_auth", False)),
            connected=False,
        )

        conn = self._open_connection("postgres")
        try:
            cur = conn.cursor()
            cur.execute("SELECT version()")
            version = cur.fetchone()[0]
            cur.execute(
                "SELECT datname FROM pg_database WHERE datistemplate = false ORDER BY datname"
            )
            existing_dbs = [r[0] for r in cur.fetchall()]
            self.config.connected = True
            self.config.server_version = version
            return {
                "connected": True,
                "server_version": version,
                "existing_databases": existing_dbs,
                "cluster_id": self.config.cluster_id,
                "instance_id": self.config.instance_id,
                "ip_type": self.config.ip_type,
            }
        finally:
            conn.close()

    def list_existing_databases(self) -> list[str]:
        if not self.config.connected:
            return []
        conn = self._open_connection("postgres")
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT datname FROM pg_database WHERE datistemplate = false ORDER BY datname"
            )
            return [r[0] for r in cur.fetchall()]
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # Database & Schema Provisioning
    # ------------------------------------------------------------------
    def ensure_use_case_db(self, use_case_id: str, seed_count: int = 40) -> dict[str, Any]:
        if not self.config.connected:
            raise RuntimeError("Not connected to an AlloyDB cluster. Connect first.")
        if use_case_id not in USE_CASES:
            raise ValueError(f"Unknown use case: {use_case_id}")

        uc = USE_CASES[use_case_id]
        db_name = uc["db_name"]
        created_db = False
        notes: list[str] = []

        # 1. Check / Create database in `postgres`
        admin_conn = self._open_connection("postgres")
        try:
            admin_conn.autocommit = True
            cur = admin_conn.cursor()
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            if cur.fetchone() is None:
                cur.execute(f'CREATE DATABASE "{db_name}"')
                created_db = True
                notes.append(f"Created database '{db_name}' on primary instance.")
            else:
                notes.append(f"Database '{db_name}' already exists; verified schema.")
        finally:
            admin_conn.close()

        # 2. Connect to target DB, enable AI extension/flags, create tables, seed
        conn = self._open_connection(db_name)
        ai_ext_version = "not installed"
        ai_functions_count = 0
        try:
            conn.autocommit = True
            cur = conn.cursor()

            # Try installing google_ml_integration and vector extensions
            try:
                cur.execute("CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;")
                cur.execute(
                    "SELECT extversion FROM pg_extension WHERE extname = 'google_ml_integration'"
                )
                row = cur.fetchone()
                if row:
                    ai_ext_version = row[0]
                    notes.append(f"google_ml_integration v{ai_ext_version} ready.")
            except Exception as exc:
                notes.append(f"Note on google_ml_integration: {exc}")

            try:
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            except Exception:
                pass

            # Try enabling AI query engine DB-level flags (safe if not permitted)
            for flag in (
                "google_ml_integration.enable_ai_query_engine",
                "google_ml_integration.enable_preview_ai_functions",
                "google_ml_integration.enable_ai_function_acceleration",
            ):
                try:
                    cur.execute(f'ALTER DATABASE "{db_name}" SET {flag} = \'on\';')
                except Exception:
                    pass

            # Create schema tables and indexes
            for stmt in [s.strip() for s in uc["schema_sql"].split(";") if s.strip()]:
                cur.execute(stmt)

            # Seed lookup table
            lookup_sql, lookup_rows = get_seed_lookup_inserts(use_case_id)
            for r in lookup_rows:
                cur.execute(lookup_sql, r)

            # Seed primary telemetry/events table if low count
            primary_table = uc["primary_table"]
            cur.execute(f"SELECT COUNT(*) FROM {primary_table}")
            current_count = int(cur.fetchone()[0])

            seeded_now = 0
            if current_count < 25 and seed_count > 0:
                ins_sql, batch_rows = generate_batch_rows(
                    use_case_id, count=seed_count, spread_minutes=240
                )
                for r in batch_rows:
                    cur.execute(ins_sql, r)
                seeded_now = len(batch_rows)
                current_count += seeded_now
                notes.append(f"Seeded {seeded_now} realistic historical records for immediate AI demos.")

            # Count available ai.* functions
            try:
                cur.execute(
                    """
                    SELECT COUNT(DISTINCT p.proname)
                    FROM pg_proc p
                    JOIN pg_namespace n ON p.pronamespace = n.oid
                    WHERE n.nspname = 'ai'
                    """
                )
                ai_functions_count = int(cur.fetchone()[0])
            except Exception:
                ai_functions_count = 0

            # Fetch current DB size
            cur.execute(
                "SELECT pg_size_pretty(pg_database_size(current_database())), pg_database_size(current_database())"
            )
            size_row = cur.fetchone()
            db_size_pretty = str(size_row[0]) if size_row else None
            db_size_bytes = int(size_row[1]) if size_row else 0

            self.ingestion.use_case_id = use_case_id
            self.ingestion.db_name = db_name
            self.ingestion.total_rows_in_db = current_count
            self.ingestion.db_size_pretty = db_size_pretty
            self.ingestion.db_size_bytes = db_size_bytes

            return {
                "use_case_id": use_case_id,
                "db_name": db_name,
                "created_db": created_db,
                "seeded_rows": seeded_now,
                "total_rows": current_count,
                "db_size_pretty": db_size_pretty,
                "db_size_bytes": db_size_bytes,
                "ai_extension_version": ai_ext_version,
                "ai_functions_count": ai_functions_count,
                "notes": notes,
            }
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # AI Capabilities Inspector
    # ------------------------------------------------------------------
    def inspect_ai_capabilities(self, db_name: str) -> dict[str, Any]:
        if not self.config.connected:
            raise RuntimeError("Not connected to AlloyDB.")
        conn = self._open_connection(db_name)
        try:
            conn.autocommit = True
            cur = conn.cursor()

            ext_version = None
            cur.execute(
                "SELECT extversion FROM pg_extension WHERE extname = 'google_ml_integration'"
            )
            r = cur.fetchone()
            if r:
                ext_version = r[0]

            flags: dict[str, str] = {}
            for flag in (
                "google_ml_integration.enable_ai_query_engine",
                "google_ml_integration.enable_preview_ai_functions",
                "google_ml_integration.enable_ai_function_acceleration",
                "google_ml_integration.enable_model_support",
            ):
                try:
                    cur.execute(f"SHOW {flag}")
                    flags[flag] = str(cur.fetchone()[0])
                except Exception:
                    flags[flag] = "unavailable"

            ai_funcs: list[dict[str, str]] = []
            try:
                cur.execute(
                    """
                    SELECT DISTINCT p.proname, pg_get_function_identity_arguments(p.oid) AS args
                    FROM pg_proc p
                    JOIN pg_namespace n ON p.pronamespace = n.oid
                    WHERE n.nspname = 'ai'
                    ORDER BY p.proname
                    LIMIT 60
                    """
                )
                ai_funcs = [{"name": f"ai.{row[0]}", "args": row[1]} for row in cur.fetchall()]
            except Exception:
                pass

            return {
                "db_name": db_name,
                "google_ml_integration_version": ext_version,
                "flags": flags,
                "installed_ai_functions": ai_funcs,
            }
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # SQL Execution
    # ------------------------------------------------------------------
    @staticmethod
    def _has_multiple_statements(sql: str) -> bool:
        """Return True if *sql* contains more than one statement (unquoted ';' followed by SQL)."""
        i = 0
        n = len(sql)
        seen_semicolon = False
        while i < n:
            ch = sql[i]
            # Line comment
            if ch == "-" and i + 1 < n and sql[i + 1] == "-":
                end = sql.find("\n", i + 2)
                i = n if end == -1 else end + 1
                continue
            # Block comment
            if ch == "/" and i + 1 < n and sql[i + 1] == "*":
                end = sql.find("*/", i + 2)
                i = n if end == -1 else end + 2
                continue
            # Single-quoted string or double-quoted identifier
            if ch in ("'", '"'):
                if seen_semicolon:
                    return True
                quote = ch
                i += 1
                while i < n:
                    if sql[i] == quote:
                        if i + 1 < n and sql[i + 1] == quote:
                            i += 2
                            continue
                        i += 1
                        break
                    i += 1
                continue
            # Dollar-quoted string ($tag$...$tag$)
            if ch == "$":
                j = i + 1
                while j < n and (sql[j].isalnum() or sql[j] == "_"):
                    j += 1
                if j < n and sql[j] == "$":
                    if seen_semicolon:
                        return True
                    tag = sql[i : j + 1]
                    end = sql.find(tag, j + 1)
                    i = n if end == -1 else end + len(tag)
                    continue
            if ch == ";":
                if seen_semicolon:
                    return True
                seen_semicolon = True
                i += 1
                continue
            if not ch.isspace() and seen_semicolon:
                return True
            i += 1
        return False

    def execute_query(
        self,
        db_name: str,
        sql: str,
        enable_ai_flags: bool = True,
        target_instance_uri: str | None = None,
        read_only: bool = True,
    ) -> dict[str, Any]:
        if not self.config.connected:
            raise RuntimeError("Not connected to AlloyDB.")

        if read_only and self._has_multiple_statements(sql):
            raise ValueError(
                "Multiple SQL statements are not permitted in read-only query execution."
            )

        t0 = time.perf_counter()
        conn = self._open_connection(db_name, instance_uri=target_instance_uri)
        try:
            conn.autocommit = True
            cur = conn.cursor()

            if enable_ai_flags:
                for flag in (
                    "google_ml_integration.enable_ai_query_engine",
                    "google_ml_integration.enable_preview_ai_functions",
                    "google_ml_integration.enable_ai_function_acceleration",
                ):
                    try:
                        cur.execute(f"SET {flag} = 'on'")
                    except Exception:
                        pass

            if read_only:
                conn.autocommit = False
                cur.execute("SET TRANSACTION READ ONLY")

            cur.execute(sql)
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

            columns: list[str] = []
            rows: list[dict[str, Any]] = []
            if cur.description:
                columns = [desc[0] for desc in cur.description]
                raw_rows = cur.fetchall()
                for row in raw_rows:
                    rows.append({col: _json_safe(val) for col, val in zip(columns, row)})

            effective_uri = target_instance_uri or self.config.instance_uri
            executed_instance = (
                effective_uri.split("/")[-1] if effective_uri else self.config.instance_id or "direct"
            )
            is_read_pool = bool(
                target_instance_uri and target_instance_uri != self.config.instance_uri
            )

            return {
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "elapsed_ms": elapsed_ms,
                "db_name": db_name,
                "executed_instance": executed_instance,
                "is_read_pool": is_read_pool,
            }
        finally:
            if read_only:
                try:
                    conn.rollback()
                except Exception:
                    pass
            conn.close()

    def fetch_recent_rows(self, use_case_id: str, limit: int = 30) -> dict[str, Any]:
        if use_case_id not in USE_CASES:
            raise ValueError(f"Unknown use case: {use_case_id}")
        uc = USE_CASES[use_case_id]
        db_name = uc["db_name"]

        if use_case_id == "iot_weather":
            sql = f"""
                SELECT t.reading_id, s.city, s.country, t.recorded_at,
                       t.temp_c, t.humidity_pct, t.wind_kph, t.air_quality_index, t.sensor_report
                FROM weather_telemetry t
                JOIN weather_stations s ON t.station_id = s.station_id
                ORDER BY t.recorded_at DESC
                LIMIT {int(limit)}
            """
        elif use_case_id == "fraud_detection":
            sql = f"""
                SELECT m.tx_id, a.holder_name, m.receiver_name, m.amount_usd,
                       m.source_country, m.dest_country, m.channel, m.status, m.created_at, m.merchant_memo
                FROM money_transfers m
                JOIN accounts a ON m.sender_account_id = a.account_id
                ORDER BY m.created_at DESC
                LIMIT {int(limit)}
            """
        elif use_case_id == "gaming":
            sql = f"""
                SELECT e.event_id, p.gamertag, p.rank_tier, e.game_mode, e.map_name,
                       e.kills, e.deaths, e.latency_ms, e.recorded_at, e.chat_message, e.telemetry_note
                FROM match_events e
                JOIN players p ON e.player_id = p.player_id
                ORDER BY e.recorded_at DESC
                LIMIT {int(limit)}
            """
        else:
            sql = f"""
                SELECT e.event_id, a.hostname, a.department, a.criticality,
                       e.event_type, e.severity, e.source_ip, e.user_principal, e.event_time, e.raw_log
                FROM security_events e
                JOIN org_assets a ON e.asset_id = a.asset_id
                ORDER BY e.event_time DESC
                LIMIT {int(limit)}
            """

        result = self.execute_query(db_name, sql, enable_ai_flags=False)
        # Also refresh total count
        cnt_res = self.execute_query(
            db_name, f"SELECT COUNT(*) AS cnt FROM {uc['primary_table']}", enable_ai_flags=False
        )
        total = int(cnt_res["rows"][0]["cnt"]) if cnt_res["rows"] else 0
        self.ingestion.total_rows_in_db = total
        result["total_rows"] = total
        return result

    # ------------------------------------------------------------------
    # Continuous Ingestion & Burst Insert
    # ------------------------------------------------------------------
    def _fetch_db_size_sync(self, db_name: str) -> tuple[str | None, int]:
        if not self.config.connected or not db_name:
            return None, 0
        conn = self._open_connection(db_name)
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT pg_size_pretty(pg_database_size(current_database())), pg_database_size(current_database())"
            )
            row = cur.fetchone()
            if row:
                return str(row[0]), int(row[1])
            return None, 0
        finally:
            conn.close()

    def _execute_multirow_insert(
        self, conn: pg8000.dbapi.Connection, use_case_id: str, count: int
    ) -> int:
        sql, batch_rows = generate_batch_rows(use_case_id, count=count, spread_minutes=0)
        if not batch_rows:
            return 0
        # Use PostgreSQL COPY FROM STDIN (CSV) for true high-throughput 250 / 600 / 1500 rows/sec
        target = sql.split("INSERT INTO", 1)[1].split("VALUES", 1)[0].strip()
        buf = io.StringIO()
        writer = csv.writer(buf)
        for row in batch_rows:
            writer.writerow(row)
        buf.seek(0)
        cur = conn.cursor()
        cur.execute(f"COPY {target} FROM STDIN WITH (FORMAT csv)", stream=buf)
        conn.commit()
        return len(batch_rows)

    def _insert_batch_sync(self, use_case_id: str, count: int) -> int:
        db_name = USE_CASES[use_case_id]["db_name"]
        conn = self._open_connection(db_name)
        try:
            return self._execute_multirow_insert(conn, use_case_id, count)
        finally:
            conn.close()

    async def burst_insert(self, use_case_id: str, count: int) -> dict[str, Any]:
        if not self.config.connected:
            raise RuntimeError("Not connected to AlloyDB.")
        count = max(1, min(int(count), 5000))
        db_name = USE_CASES[use_case_id]["db_name"]
        inserted = await asyncio.to_thread(self._insert_batch_sync, use_case_id, count)
        size_pretty, size_bytes = await asyncio.to_thread(self._fetch_db_size_sync, db_name)
        self.ingestion.use_case_id = use_case_id
        self.ingestion.db_name = db_name
        self.ingestion.session_inserted += inserted
        self.ingestion.total_rows_in_db += inserted
        self.ingestion.db_size_pretty = size_pretty
        self.ingestion.db_size_bytes = size_bytes
        self.ingestion.history.append(
            {
                "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S"),
                "inserted": inserted,
                "total_rows": self.ingestion.total_rows_in_db,
            }
        )
        return {
            "inserted": inserted,
            "total_rows_in_db": self.ingestion.total_rows_in_db,
            "session_inserted": self.ingestion.session_inserted,
            "db_size_pretty": size_pretty,
            "db_size_bytes": size_bytes,
        }

    async def start_ingestion(self, use_case_id: str, rows_per_sec: int) -> dict[str, Any]:
        if not self.config.connected:
            raise RuntimeError("Not connected to AlloyDB.")
        if use_case_id not in USE_CASES:
            raise ValueError(f"Unknown use case: {use_case_id}")

        await self.stop_ingestion()
        self.ingestion.running = True
        self.ingestion.use_case_id = use_case_id
        self.ingestion.db_name = USE_CASES[use_case_id]["db_name"]
        self.ingestion.rows_per_sec = max(1, min(int(rows_per_sec), 5000))
        self.ingestion.last_error = None
        self.ingestion.started_at = datetime.now(timezone.utc).isoformat()
        self._ingest_task = asyncio.create_task(self._ingestion_loop())
        return self.get_ingestion_status()

    def update_ingestion_rate(self, rows_per_sec: int) -> dict[str, Any]:
        self.ingestion.rows_per_sec = max(1, min(int(rows_per_sec), 5000))
        return self.get_ingestion_status()

    async def stop_ingestion(self) -> dict[str, Any]:
        self.ingestion.running = False
        if self._ingest_task is not None and not self._ingest_task.done():
            self._ingest_task.cancel()
            try:
                await self._ingest_task
            except asyncio.CancelledError:
                pass
        self._ingest_task = None
        if self.config.connected and self.ingestion.db_name:
            try:
                size_pretty, size_bytes = await asyncio.to_thread(
                    self._fetch_db_size_sync, self.ingestion.db_name
                )
                self.ingestion.db_size_pretty = size_pretty
                self.ingestion.db_size_bytes = size_bytes
            except Exception:
                pass
        return self.get_ingestion_status()

    def stop_ingestion_sync(self) -> None:
        self.ingestion.running = False
        if self._ingest_task is not None and not self._ingest_task.done():
            self._ingest_task.cancel()
        self._ingest_task = None

    async def _ingestion_loop(self) -> None:
        conn: pg8000.dbapi.Connection | None = None
        try:
            while self.ingestion.running and self.ingestion.use_case_id:
                t0 = time.perf_counter()
                rate = self.ingestion.rows_per_sec
                uc_id = self.ingestion.use_case_id
                db_name = USE_CASES[uc_id]["db_name"]
                try:
                    if conn is None:
                        conn = await asyncio.to_thread(self._open_connection, db_name)
                    inserted = await asyncio.to_thread(
                        self._execute_multirow_insert, conn, uc_id, rate
                    )
                    self.ingestion.session_inserted += inserted
                    self.ingestion.total_rows_in_db += inserted
                    self.ingestion.last_error = None
                    self.ingestion.history.append(
                        {
                            "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S"),
                            "inserted": inserted,
                            "total_rows": self.ingestion.total_rows_in_db,
                        }
                    )
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    self.ingestion.last_error = str(exc)
                    if conn is not None:
                        try:
                            conn.close()
                        except Exception:
                            pass
                        conn = None
                    await asyncio.sleep(1.5)
                    continue

                elapsed = time.perf_counter() - t0
                sleep_for = max(0.05, 1.0 - elapsed)
                await asyncio.sleep(sleep_for)
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    def get_ingestion_status(self) -> dict[str, Any]:
        return {
            "running": self.ingestion.running,
            "use_case_id": self.ingestion.use_case_id,
            "db_name": self.ingestion.db_name,
            "rows_per_sec": self.ingestion.rows_per_sec,
            "session_inserted": self.ingestion.session_inserted,
            "total_rows_in_db": self.ingestion.total_rows_in_db,
            "db_size_pretty": self.ingestion.db_size_pretty,
            "db_size_bytes": self.ingestion.db_size_bytes,
            "last_error": self.ingestion.last_error,
            "started_at": self.ingestion.started_at,
            "history": list(self.ingestion.history),
        }


manager = AlloyDBManager()
