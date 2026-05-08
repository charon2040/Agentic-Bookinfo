# agent-harness

TypeScript service that will wrap the Pi Agent SDK, expose REST/WS endpoints,
forward tool calls to MCP gateways, and enforce the confirmation gate.

```bash
npm install
npm run dev
```

Current scaffold exposes:

- `GET /health`
- `POST /v1/sessions`
- `POST /v1/chat/completions`
- `POST /v1/confirmations/:id`
