#!/usr/bin/env sh
set -eu

NAMESPACE="${NAMESPACE:-bookinfo}"
DEFAULT_MODEL="${DEFAULT_MODEL:-mock:scripted}"

kubectl create namespace "$NAMESPACE" --dry-run=client -o yaml | kubectl apply -f -
kubectl -n "$NAMESPACE" create secret generic agentic-bookinfo-llm \
  --from-literal=default-model="$DEFAULT_MODEL" \
  --from-literal=anthropic-api-key="${ANTHROPIC_API_KEY:-}" \
  --from-literal=deepseek-api-key="${DEEPSEEK_API_KEY:-}" \
  --dry-run=client -o yaml | kubectl apply -f -

echo "agentic-bookinfo-llm secret is ready in namespace $NAMESPACE."
