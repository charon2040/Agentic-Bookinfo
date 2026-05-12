#!/usr/bin/env sh
set -eu

OUT="${1:-audit-export.json}"
REDIS_CLI="${REDIS_CLI:-redis-cli}"
REDIS_URL="${REDIS_URL:-redis://localhost:6379}"

if command -v "$REDIS_CLI" >/dev/null 2>&1; then
  "$REDIS_CLI" -u "$REDIS_URL" XRANGE agentic-bookinfo:audit - + > "$OUT"
else
  printf '[]\n' > "$OUT"
fi

echo "Audit export written to $OUT."
