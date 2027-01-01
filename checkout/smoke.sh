#!/usr/bin/env bash
# Fast liveness: API health, UI shell, proxied missions, pytest (demo fixtures; no o-my/redis).
set -euo pipefail
: "${PORT:?}"
: "${API_PORT:?}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

health="$(curl -fsS "http://127.0.0.1:${API_PORT}/api/health")"
grep -q '"status"[[:space:]]*:[[:space:]]*"ok"' <<<"$health"
grep -q 'version' <<<"$health"

curl -fsS "http://127.0.0.1:${PORT}/" | grep -q 'Platform Debrief'

missions="$(curl -fsS "http://127.0.0.1:${PORT}/api/missions")"
grep -q 'msn-demo-strike-recon' <<<"$missions"

make test