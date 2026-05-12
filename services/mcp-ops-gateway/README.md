# mcp-ops-gateway

Python gateway for Kubernetes, Istio, Prometheus, Jaeger, and Chaos Mesh MCP
tools. Write tools must report confirmation requirements before applying any
change.

```bash
pip install -e .
uvicorn ops_gateway.server:app --reload --port 8000
```

Exposes `GET /health`, `GET /tools`, and JSON-RPC-compatible `POST /mcp`.
