# sre-agent

FastAPI runtime for SRE diagnosis and remediation planning. It is invoked by
`agent-harness` and must never apply write operations without a confirmation
gate.

```bash
pip install -e .
uvicorn sre_agent.server:app --reload --port 8080
```

Exposes `GET /health`, A2A `POST /message:send`, streaming
`POST /message:stream`, and compatibility `POST /v1/run`.
