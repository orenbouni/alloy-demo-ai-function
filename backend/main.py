from __future__ import annotations

import asyncio
import hmac
import logging
import os
import secrets
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ai_demos import AI_DEMOS, AI_FUNCTION_CATALOG, AI_SUBJECTS
from alloydb_manager import detect_default_project, manager
from use_cases import get_use_case_metadata

logger = logging.getLogger("alloydb_demo")

_env_token = os.environ.get("API_AUTH_TOKEN", "").strip()
if _env_token:
    API_AUTH_TOKEN = _env_token
else:
    API_AUTH_TOKEN = secrets.token_urlsafe(32)
    logger.warning(
        "API_AUTH_TOKEN not set; generated an ephemeral Bearer token for this process. "
        "Set API_AUTH_TOKEN in the environment (or run via start.sh) to configure a shared token."
    )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await manager.stop_ingestion()
    manager.close()


app = FastAPI(
    title="AlloyDB AI Query Engine Demo API",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def require_api_auth(request: Request, call_next):
    if request.url.path.startswith("/api/") and request.method != "OPTIONS":
        auth_header = request.headers.get("authorization", "")
        scheme, _, token = auth_header.partition(" ")
        if scheme.lower() != "bearer" or not token or not hmac.compare_digest(token, API_AUTH_TOKEN):
            return JSONResponse(
                status_code=401,
                content={"detail": "Unauthorized: missing or invalid Bearer token."},
                headers={"WWW-Authenticate": "Bearer"},
            )
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ConnectRequest(BaseModel):
    project_id: str
    region: str = ""
    cluster_id: str = ""
    instance_id: str = ""
    instance_uri: str = ""
    ip_type: str = "PUBLIC"
    direct_host: str = "127.0.0.1"
    direct_port: int = 5432
    db_user: str = "postgres"
    db_password: str = ""
    use_iam_auth: bool = False


class ProvisionUseCaseRequest(BaseModel):
    use_case_id: str
    seed_count: int = 40


class IngestionStartRequest(BaseModel):
    use_case_id: str
    rows_per_sec: int = 5


class IngestionRateRequest(BaseModel):
    rows_per_sec: int


class BurstInsertRequest(BaseModel):
    use_case_id: str
    count: int = 100


class ExecuteQueryRequest(BaseModel):
    db_name: str
    sql: str
    enable_ai_flags: bool = True
    target_instance_uri: str | None = None


class CreateReadPoolRequest(BaseModel):
    project_id: str
    region: str
    cluster_id: str
    instance_id: str
    node_count: int = 1
    cpu_count: int = 2
    enable_public_ip: bool = True


@app.get("/api/health")
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "default_project": detect_default_project(),
        "connected": manager.config.connected,
        "cluster_id": manager.config.cluster_id,
        "instance_id": manager.config.instance_id,
        "ip_type": manager.config.ip_type,
    }


@app.get("/api/clusters")
async def list_clusters(project_id: str = Query(default="")) -> dict[str, Any]:
    proj = project_id.strip() or detect_default_project()
    try:
        clusters = await asyncio.to_thread(manager.list_clusters, proj)
        return {"project_id": proj, "clusters": clusters}
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to list AlloyDB clusters for project '{proj}': {exc}",
        )


@app.post("/api/clusters/read-pool")
async def create_read_pool(req: CreateReadPoolRequest) -> dict[str, Any]:
    try:
        return await asyncio.to_thread(
            manager.create_read_pool,
            req.project_id,
            req.region,
            req.cluster_id,
            req.instance_id,
            req.node_count,
            req.cpu_count,
            req.enable_public_ip,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/operations")
async def get_operation(name: str = Query(...)) -> dict[str, Any]:
    try:
        return await asyncio.to_thread(manager.get_operation_status, name)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/connect")
async def connect_cluster(req: ConnectRequest) -> dict[str, Any]:
    try:
        res = await asyncio.to_thread(manager.test_and_set_connection, req.model_dump())
        return res
    except Exception as exc:
        print(f"[/api/connect] ERROR ({req.cluster_id} / {req.ip_type} / iam={req.use_iam_auth}): {exc}", flush=True)
        # Format pg8000 DatabaseError dicts cleanly for the UI
        msg = str(exc)
        if exc.args and isinstance(exc.args[0], dict) and "M" in exc.args[0]:
            msg = exc.args[0]["M"]
        raise HTTPException(
            status_code=400,
            detail=f"Connection failed: {msg}",
        )


@app.get("/api/use-cases")
async def list_use_cases() -> dict[str, Any]:
    existing_dbs: list[str] = []
    if manager.config.connected:
        try:
            existing_dbs = await asyncio.to_thread(manager.list_existing_databases)
        except Exception:
            existing_dbs = []
    use_cases = get_use_case_metadata()
    for uc in use_cases:
        uc["exists_on_cluster"] = uc["db_name"] in existing_dbs
    return {"use_cases": use_cases, "existing_databases": existing_dbs}


@app.post("/api/use-cases/provision")
async def provision_use_case(req: ProvisionUseCaseRequest) -> dict[str, Any]:
    try:
        res = await asyncio.to_thread(
            manager.ensure_use_case_db, req.use_case_id, req.seed_count
        )
        return res
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/use-cases/{use_case_id}/rows")
async def get_recent_rows(use_case_id: str, limit: int = 30) -> dict[str, Any]:
    try:
        return await asyncio.to_thread(manager.fetch_recent_rows, use_case_id, limit)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/ai/catalog")
async def get_ai_catalog(use_case_id: str = Query(default="iot_weather")) -> dict[str, Any]:
    demos = AI_DEMOS.get(use_case_id, {})
    return {
        "subjects": AI_SUBJECTS,
        "functions": AI_FUNCTION_CATALOG,
        "demos": demos,
        "use_case_id": use_case_id,
    }


@app.get("/api/ai/inspect")
async def inspect_ai(db_name: str = Query(...)) -> dict[str, Any]:
    try:
        return await asyncio.to_thread(manager.inspect_ai_capabilities, db_name)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/query")
async def run_query(req: ExecuteQueryRequest) -> dict[str, Any]:
    try:
        return await asyncio.to_thread(
            manager.execute_query,
            req.db_name,
            req.sql,
            req.enable_ai_flags,
            req.target_instance_uri,
            True,
        )
    except Exception as exc:
        msg = str(exc)
        hint = None
        if "read-only transaction" in msg.lower() or "multiple sql statements" in msg.lower():
            hint = (
                "Queries submitted via /api/query execute inside a single-statement "
                "READ ONLY transaction; DDL/DML statements are not permitted."
            )
        elif "schema \"ai\" does not exist" in msg or "function ai." in msg:
            hint = (
                "The AlloyDB AI Query Engine functions require google_ml_integration >= 1.6 "
                "and the instance flag google_ml_integration.enable_ai_query_engine=on. "
                "Enable via: gcloud alloydb instances update <INSTANCE> --database-flags "
                "google_ml_integration.enable_ai_query_engine=on --region=<REGION> --cluster=<CLUSTER>"
            )
        elif "permission denied" in msg.lower() or "vertex" in msg.lower():
            hint = (
                "Verify the AlloyDB cluster service account has roles/aiplatform.user "
                "and Vertex AI API is enabled in your project."
            )
        raise HTTPException(
            status_code=400,
            detail={"error": msg, "hint": hint},
        )


@app.get("/api/ingestion/status")
async def ingestion_status() -> dict[str, Any]:
    return manager.get_ingestion_status()


@app.post("/api/ingestion/start")
async def ingestion_start(req: IngestionStartRequest) -> dict[str, Any]:
    try:
        return await manager.start_ingestion(req.use_case_id, req.rows_per_sec)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/ingestion/rate")
async def ingestion_rate(req: IngestionRateRequest) -> dict[str, Any]:
    return manager.update_ingestion_rate(req.rows_per_sec)


@app.post("/api/ingestion/stop")
async def ingestion_stop() -> dict[str, Any]:
    return await manager.stop_ingestion()


@app.post("/api/ingestion/burst")
async def ingestion_burst(req: BurstInsertRequest) -> dict[str, Any]:
    try:
        return await manager.burst_insert(req.use_case_id, req.count)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
