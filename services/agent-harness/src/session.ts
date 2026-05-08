import { randomUUID } from "node:crypto";
import { createBookinfoPiSession, type BookinfoPiSession } from "./piSession.js";

export type AgentType = "business" | "ops";

export interface SessionRecord {
  session_id: string;
  agent_type: AgentType;
  user_label: string;
  expires_at: number;
}

const sessions = new Map<string, SessionRecord>();
const piSessions = new Map<string, BookinfoPiSession>();

export function isAgentType(value: unknown): value is AgentType {
  return value === "business" || value === "ops";
}

export function createSession(agentType: AgentType, userLabel?: string): SessionRecord {
  const session = {
    session_id: randomUUID(),
    agent_type: agentType,
    user_label: userLabel ?? "demo-user",
    expires_at: Math.floor(Date.now() / 1000) + 3600,
  };
  sessions.set(session.session_id, session);
  return session;
}

export async function getOrCreatePiSession(options: {
  agentType: AgentType;
  sessionId?: string;
  model?: string;
}): Promise<{ sessionId: string; session: BookinfoPiSession; temporary: boolean }> {
  const existing = options.sessionId ? sessions.get(options.sessionId) : undefined;
  if (existing && existing.agent_type !== options.agentType) {
    throw new Error("session_agent_type_mismatch");
  }

  const record = existing ?? createSession(options.agentType);
  const cached = piSessions.get(record.session_id);
  if (cached) {
    return { sessionId: record.session_id, session: cached, temporary: !options.sessionId };
  }

  const session = await createBookinfoPiSession({
    agentType: options.agentType,
    model: options.model ?? "mock:scripted",
  });
  piSessions.set(record.session_id, session);
  return { sessionId: record.session_id, session, temporary: !options.sessionId };
}

export function resetInMemorySessionsForTests() {
  for (const session of piSessions.values()) session.dispose?.();
  piSessions.clear();
  sessions.clear();
}

export function createSessionResponse(agentType: AgentType, userLabel?: string) {
  const session = createSession(agentType, userLabel);
  return {
    session_id: session.session_id,
    agent_type: session.agent_type,
    user_label: session.user_label,
    expires_at: session.expires_at,
  };
}
