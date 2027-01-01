#!/usr/bin/env bash
# Start FastAPI + Vite on checkout-assigned loopback ports (demo Parquet fixtures).
set -euo pipefail
: "${CHECKOUT_ARTIFACTS:?}"
: "${PORT:?}"
: "${API_PORT:?}"
: "${LOOP_ROOT:?}"

# shellcheck source=/dev/null
source "${LOOP_ROOT}/scripts/checkout/_lib.sh"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PIDS="${CHECKOUT_ARTIFACTS}/pids.txt"
: >"$PIDS"

start_bg() {
  local log_name="$1"
  shift
  setsid "$@" >>"${CHECKOUT_ARTIFACTS}/${log_name}" 2>&1 &
  echo $! >>"$PIDS"
}

if [[ ! -x .venv/bin/uvicorn ]]; then
  make install
fi

if [[ ! -f data/debrief/msn-demo-strike-recon.parquet ]]; then
  .venv/bin/python -m omy_debrief.demo.generate --out data/debrief
fi

export DEBRIEF_DATA_DIR="${DEBRIEF_DATA_DIR:-data/debrief}"
export PYTHONPATH=src
export DEBRIEF_API_PROXY="http://127.0.0.1:${API_PORT}"

start_bg backend.log .venv/bin/uvicorn omy_debrief.api.app:app \
  --host 127.0.0.1 --port "$API_PORT"
wait_for_port "$API_PORT" 60

cd frontend
start_bg frontend.log npm run dev -- --host 127.0.0.1 --port "$PORT"
cd "$ROOT"
wait_for_port "$PORT" 60