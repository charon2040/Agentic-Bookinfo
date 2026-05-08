# Ops Tool Schemas

This directory is the source of truth for ops MCP tool JSON schemas.
Destructive tools must include annotations that require confirmation, and the
harness must enforce those annotations for REST, WebSocket, and
`/v1/chat/completions` traffic.
