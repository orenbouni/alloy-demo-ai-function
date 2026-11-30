#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Starting AlloyDB AI Query Engine Demo..."
echo "  Backend API : http://localhost:8000"
echo "  Frontend UI : http://localhost:5173"

(
  cd "$ROOT_DIR/backend"
  exec "$ROOT_DIR/backend/.venv/bin/uvicorn" main:app --host 0.0.0.0 --port 8000 --reload
) &
BACKEND_PID=$!

(
  cd "$ROOT_DIR/frontend"
  exec npm run dev
) &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true" EXIT INT TERM
wait
