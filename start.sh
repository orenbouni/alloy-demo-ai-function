#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "${API_AUTH_TOKEN:-}" ]]; then
  API_AUTH_TOKEN="$("$ROOT_DIR/backend/.venv/bin/python" -c 'import secrets; print(secrets.token_urlsafe(32))')"
fi
export API_AUTH_TOKEN

echo "Starting AlloyDB AI Query Engine Demo..."
echo "  Backend API : http://127.0.0.1:8000 (Bearer auth enabled)"
echo "  Frontend UI : http://localhost:5173"

(
  cd "$ROOT_DIR/backend"
  exec "$ROOT_DIR/backend/.venv/bin/uvicorn" main:app --host 127.0.0.1 --port 8000 --reload
) &
BACKEND_PID=$!

(
  cd "$ROOT_DIR/frontend"
  exec npm run dev
) &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true" EXIT INT TERM
wait
