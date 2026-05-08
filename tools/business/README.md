# Business Tool Schemas

This directory is the source of truth for business MCP tool JSON schemas.
Implementations in `services/mcp-business-gateway`, `productpage-agent`, and
TypeScript callers should load or generate types from these files.

Business tools must only use legacy Bookinfo data or the small seed dataset in
`mcp-business-gateway`.
