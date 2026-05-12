# Agentic-Bookinfo

Agentic-Bookinfo is a monorepo scaffold for evolving the Istio Bookinfo
sample into an agentic microservice platform. The project keeps legacy
Bookinfo as the source of truth, then adds a React web UI, a Pi Agent SDK
harness, MCP gateways, and small business/SRE agents around it.

This repository intentionally does not create a full book catalog system.
Business data comes from legacy Bookinfo and the small seed dataset owned by
`mcp-business-gateway`. `productpage-agent` orchestrates, summarizes, and
falls back to legacy REST; it does not persist business data. SRE write
operations must pass through a confirmation gate, including calls made through
`/v1/chat/completions`.

## Layout

```text
tools/                         MCP tool schema source of truth
services/web-ui                React + Vite user interface
services/agent-harness         Pi Agent SDK harness and confirmation gate
services/mcp-business-gateway  Business MCP tools and Bookinfo adapters
services/mcp-ops-gateway       Ops MCP tools for K8s/Istio/observability
services/sre-agent             SRE agent runtime
services/productpage-agent     Business orchestration agent
services/reviews-agent         Review analysis agent
deploy/chart                   Helm chart skeleton
deploy/chaos                   Chaos Mesh experiment skeletons
scripts                        Local development and demo helpers
tests                          Scaffold, tool, and e2e tests
```

## Quick Start

```bash
make doctor
make test
cd services/agent-harness && npm test && npm run build
cd ../web-ui && npm install && npm run build
docker compose -f docker-compose.dev.yml up --build
```

`make doctor` checks that `node`, `python3`, `docker`, `kubectl`, and
`istioctl` are available on the developer machine.

## Service Ports

| Service | Local port |
|---|---:|
| web-ui | 5173 |
| agent-harness | 8080 |
| mcp-business-gateway | 8001 |
| mcp-ops-gateway | 8002 |
| sre-agent | 8010 |
| productpage-agent | 8020 |
| reviews-agent | 8030 |

## Demo Gates

Business stream:

```bash
curl -N http://localhost:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"mock:scripted","stream":true,"agent_type":"business","messages":[{"role":"user","content":"推荐一本评论好的书"}]}'
```

Ops confirmation:

```bash
curl -N http://localhost:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"mock:scripted","stream":true,"agent_type":"ops","messages":[{"role":"user","content":"请把 reviews 流量切到 v2"}]}'
```

## Development Boundary

- Do not add external book APIs, crawlers, catalog databases, or complex user
  profiles.
- Keep tool schemas in `tools/` as the cross-language contract.
- Mark destructive ops tools with `requires_confirmation`.
- Keep legacy Bookinfo services available for fallback and comparison.
