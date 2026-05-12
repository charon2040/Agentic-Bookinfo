# mcp-business-gateway

Python gateway for business MCP tools. It owns only the small demo seed data
needed for Bookinfo discovery and proxies richer composition to
`productpage-agent` and `reviews-agent`.

```bash
pip install -e .
uvicorn business_gateway.server:app --reload --port 8000
```

Exposes `GET /health`, `GET /tools`, and JSON-RPC-compatible `POST /mcp`.
