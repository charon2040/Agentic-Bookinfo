#!/usr/bin/env sh
set -eu

NAMESPACE="${NAMESPACE:-bookinfo}"

kubectl -n "$NAMESPACE" delete stresschaos,recoverchaos,networkchaos,podchaos \
  --all --ignore-not-found=true >/dev/null 2>&1 || true

kubectl -n "$NAMESPACE" patch virtualservice reviews --type merge -p \
  '{"spec":{"http":[{"route":[{"destination":{"host":"reviews","subset":"v1"},"weight":100},{"destination":{"host":"reviews","subset":"v2"},"weight":0},{"destination":{"host":"reviews","subset":"v3"},"weight":0}]}]}}' \
  >/dev/null 2>&1 || true

echo "Demo reset completed for namespace $NAMESPACE. Source files were not modified."
