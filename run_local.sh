#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

./.venv/bin/pip install -q -r requirements.txt

BACKEND_PORT="${BACKEND_PORT:-18080}"
FRONTEND_PORT="${FRONTEND_PORT:-5500}"

echo "Starting backend on http://127.0.0.1:${BACKEND_PORT}"
./.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port "${BACKEND_PORT}" &
BACKEND_PID=$!

cleanup() {
  kill "${BACKEND_PID}" "${FRONTEND_PID}" 2>/dev/null || true
}

trap cleanup EXIT INT TERM

echo "Starting frontend on http://127.0.0.1:${FRONTEND_PORT}/index.html"
python3 -m http.server "${FRONTEND_PORT}" --directory frontend &
FRONTEND_PID=$!

wait
