#!/usr/bin/env bash
# Tear down process groups recorded by start.sh (idempotent).
set -euo pipefail
: "${CHECKOUT_ARTIFACTS:?}"

[[ -f "${CHECKOUT_ARTIFACTS}/pids.txt" ]] || exit 0

while read -r pid; do
  [[ -n "$pid" ]] || continue
  kill -- "-$pid" 2>/dev/null || kill "$pid" 2>/dev/null || true
done <"${CHECKOUT_ARTIFACTS}/pids.txt"