export type A2aAgentName = "productpage" | "reviews" | "sre";

export interface A2aTextRequest {
  text: string;
  sessionId?: string;
  source: string;
  metadata?: Record<string, unknown>;
}

export interface A2aMessagePart {
  kind: "text";
  text: string;
}

export interface A2aMessage {
  role: "user" | "agent";
  parts: A2aMessagePart[];
}

export interface A2aSendResponse {
  message?: A2aMessage;
  artifacts?: Array<{ name: string; content: unknown }>;
  metadata?: Record<string, unknown>;
}

export function a2aBaseUrlFor(agent: A2aAgentName) {
  if (agent === "productpage") {
    return process.env.PRODUCTPAGE_AGENT_URL ?? "http://productpage-agent:8080";
  }
  if (agent === "reviews") {
    return process.env.REVIEWS_AGENT_URL ?? "http://reviews-agent:8080";
  }

  if (process.env.SRE_AGENT_A2A_URL) return process.env.SRE_AGENT_A2A_URL;
  const legacy = process.env.SRE_AGENT_URL;
  if (legacy?.endsWith("/v1/run")) return legacy.slice(0, -"/v1/run".length);
  return legacy ?? "http://sre-agent:8080";
}

export async function callA2aAgent(baseUrl: string, request: A2aTextRequest): Promise<A2aSendResponse> {
  const response = await fetch(new URL("/message:send", ensureTrailingSlash(baseUrl)), {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      message: {
        role: "user",
        parts: [{ kind: "text", text: request.text }],
      },
      metadata: {
        ...request.metadata,
        session_id: request.sessionId,
        source: request.source,
      },
    }),
  });

  if (!response.ok) {
    throw new Error(`A2A agent ${baseUrl} returned ${response.status}`);
  }

  return response.json() as Promise<A2aSendResponse>;
}

export function extractA2aText(response: A2aSendResponse) {
  return (
    response.message?.parts
      ?.filter((part) => part.kind === "text")
      .map((part) => part.text)
      .join("") ?? ""
  );
}

function ensureTrailingSlash(value: string) {
  return value.endsWith("/") ? value : `${value}/`;
}
