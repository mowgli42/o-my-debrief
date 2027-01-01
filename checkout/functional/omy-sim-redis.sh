#!/usr/bin/env bash
# Live OMS Redis recorder against sibling o-my-sim on the laptop (never vendored here).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SIBLING="${CHECKOUT_OMY_SIM_DIR:-$(cd "$ROOT/.." && pwd)/o-my-sim}"

if [[ ! -d "${SIBLING}/.git" ]]; then
  echo "SKIP: ${SIBLING} not present — live o-my-sim / Redis recorder check skipped (demo checkout uses Parquet fixtures only)"
  exit 0
fi

# CANARY: upstream
echo "NOTE: o-my-sim present at ${SIBLING}; full Redis e2e is manual (see docs/OMY-SIM-INTEGRATION.md)"
exit 0