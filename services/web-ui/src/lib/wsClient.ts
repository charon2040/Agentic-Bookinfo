const harnessUrl = import.meta.env.VITE_HARNESS_URL ?? "http://localhost:8080";

export type AgentType = "business" | "ops";

export type HarnessEvent =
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

export async function sendChatMessage(
  agentType: AgentType,
  content: string,
  onEvent: (event: HarnessEvent) => void,
) {
  const response = await fetch(`${harnessUrl}/v1/chat/completions`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      model: "mock:scripted",
      stream: true,
      agent_type: agentType,
      messages: [{ role: "user", content }],
    }),
  });

  if (!response.ok) {
    throw new Error(`Harness returned ${response.status}`);
  }
  if (!response.body) {
    throw new Error("Harness response did not include a stream body.");
  }

  await readSse(response.body, onEvent);
}

export async function submitConfirmation(confirmationId: string, approved: boolean) {
  const response = await fetch(`${harnessUrl}/v1/confirmations/${confirmationId}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ approved }),
  });
  if (!response.ok) {
    throw new Error(`Confirmation returned ${response.status}`);
  }
  return response.json() as Promise<{ confirmation_id: string; status: "applied" | "rejected" }>;
}

async function readSse(stream: ReadableStream<Uint8Array>, onEvent: (event: HarnessEvent) => void) {
  const reader = stream.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    buffer = drain(buffer, onEvent);
  }

  buffer += decoder.decode();
  drain(buffer, onEvent);
}

function drain(buffer: string, onEvent: (event: HarnessEvent) => void) {
  let next = buffer.indexOf("\n\n");
  while (next !== -1) {
    const block = buffer.slice(0, next);
    emitBlock(block, onEvent);
    buffer = buffer.slice(next + 2);
    next = buffer.indexOf("\n\n");
  }
  return buffer;
}

function emitBlock(block: string, onEvent: (event: HarnessEvent) => void) {
  const payload = block
    .split(/\r?\n/)
    .filter((line) => line.startsWith("data: "))
    .map((line) => line.slice("data: ".length))
    .join("\n")
    .trim();
  if (!payload) return;
  onEvent(JSON.parse(payload) as HarnessEvent);
}
