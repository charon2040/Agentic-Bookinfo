import { randomUUID } from "node:crypto";

export type ToolGateway = "business" | "ops";

export function gatewayUrlFor(kind: ToolGateway) {
  return kind === "business"
    ? process.env.BUSINESS_GATEWAY_URL ?? "http://127.0.0.1:8000/mcp"
    : process.env.OPS_GATEWAY_URL ?? "http://127.0.0.1:8010/mcp";
}

export interface ConfirmationRequired {
  confirmation_required: true;
  confirmation_id: string;
  operation?: string;
  args?: unknown;
  diff?: string;
  impact?: string;
}

export function isConfirmationRequired(value: unknown): value is ConfirmationRequired {
  return Boolean(
    value &&
      typeof value === "object" &&
      "confirmation_required" in value &&
      (value as { confirmation_required?: unknown }).confirmation_required === true,
  );
}

export async function callGatewayTool(kind: ToolGateway, toolName: string, args: unknown) {
  const endpoint = gatewayUrlFor(kind);
  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      accept: "application/json, text/event-stream",
      "content-type": "application/json",
    },
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: randomUUID(),
      method: "tools/call",
      params: { name: toolName, arguments: args },
      name: toolName,
      arguments: args,
    }),
  });

  if (!response.ok) {
    throw new Error(`Gateway ${endpoint} returned ${response.status}`);
  }

  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("text/event-stream")) {
    return readLastSseJson(await response.text());
  }
  return response.json();
}

export async function callSreAgent(message: string, sessionId: string) {
  const endpoint = process.env.SRE_AGENT_URL ?? "http://127.0.0.1:8010/v1/run";
  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  });

  if (!response.ok) {
    throw new Error(`sre-agent ${endpoint} returned ${response.status}`);
  }

  return response.json();
}

function readLastSseJson(streamText: string) {
  const dataLines = streamText
    .split(/\r?\n/)
    .filter((line) => line.startsWith("data: "))
    .map((line) => line.slice("data: ".length).trim())
    .filter(Boolean);
  const last = dataLines.at(-1);
  return last ? JSON.parse(last) : {};
}
