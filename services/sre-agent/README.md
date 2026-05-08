# sre-agent

FastAPI runtime for SRE diagnosis and remediation planning. It is invoked by
`agent-harness` and must never apply write operations without a confirmation
gate.

```bash
pip install -e .
uvicorn sre_agent.server:app --reload --port 8080
```

Current scaffold exposes `GET /health` and `POST /v1/run`.
