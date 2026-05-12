import type { ServerResponse } from "node:http";

export function formatSseEvent(payload: unknown) {
  return `data: ${JSON.stringify(payload)}\n\n`;
}

export function writeSseHeaders(res: ServerResponse) {
  res.writeHead(200, {
    "content-type": "text/event-stream; charset=utf-8",
    "cache-control": "no-cache, no-transform",
    connection: "keep-alive",
    "x-accel-buffering": "no",
    "access-control-allow-origin": "*",
    "access-control-allow-methods": "GET,POST,OPTIONS",
    "access-control-allow-headers": "content-type,authorization",
  });
}

export function sendSse(res: ServerResponse, payload: unknown) {
  res.write(formatSseEvent(payload));
}

export type HarnessSseEvent =
  | { type: "delta"; content: string }
  | { type: "tool_call_start"; tool: string; args?: unknown }
  | { type: "tool_call_end"; tool?: string; is_error: boolean }
  | {
      type: "confirmation_required";
      confirmation_id: string;
      operation?: string;
      args?: unknown;
      diff?: string;
      impact?: string;
    }
  | { type: "error"; message: string }
  | { type: "done" };

export function mapPiEventToSse(event: any): HarnessSseEvent | null {
  if (event.type === "message_update" && event.assistantMessageEvent?.type === "text_delta") {
    return { type: "delta", content: String(event.assistantMessageEvent.delta ?? "") };
  }

  if (event.type === "tool_execution_start") {
    return { type: "tool_call_start", tool: event.toolName, args: event.args };
  }

  if (event.type === "tool_execution_end") {
    return { type: "tool_call_end", tool: event.toolName, is_error: Boolean(event.isError) };
  }

  if (event.type === "confirmation_required") {
    return {
      type: "confirmation_required",
      confirmation_id: event.confirmation_id,
      operation: event.operation,
      args: event.args,
      diff: event.diff,
      impact: event.impact,
    };
  }

  if (event.type === "agent_end") return { type: "done" };
  if (event.type === "agent_error") return { type: "error", message: event.message };
  return null;
}
