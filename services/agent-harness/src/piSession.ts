import {
  AuthStorage,
  createAgentSession,
  defineTool,
  ModelRegistry,
  SessionManager,
  type AgentSession,
  type AgentSessionEventListener,
  type ToolDefinition,
} from "@earendil-works/pi-coding-agent";
import { Type } from "@earendil-works/pi-ai";
import { callGatewayTool, callSreAgent, isConfirmationRequired } from "./mcpToolAdapter.js";
import type { AgentType } from "./session.js";

export type BookinfoPiEvent =
  | Parameters<AgentSessionEventListener>[0]
  | {
      type: "confirmation_required";
      confirmation_id: string;
      operation?: string;
      args?: unknown;
      diff?: string;
      impact?: string;
    }
  | { type: "agent_error"; message: string };

export interface BookinfoPiSession {
  subscribe(listener: (event: BookinfoPiEvent) => void): () => void;
  prompt(message: string): Promise<void>;
  dispose?(): void;
}

export async function createBookinfoPiSession(options: {
  agentType: AgentType;
  model: string;
}): Promise<BookinfoPiSession> {
  const listeners = new Set<(event: BookinfoPiEvent) => void>();
  const customTools = options.agentType === "business" ? [createListBooksTool()] : [];
  const piSession = await createSdkSession(options.agentType, customTools, (event) => {
    for (const listener of listeners) listener(event);
  });

  if (options.model !== "mock:scripted") {
    return {
      subscribe(listener) {
        listeners.add(listener);
        return () => listeners.delete(listener);
      },
      prompt(message) {
        return piSession.prompt(message);
      },
      dispose() {
        piSession.dispose();
      },
    };
  }

  return new MockScriptedBookinfoSession(options.agentType, piSession, customTools, listeners);
}

export function describePiSessionBoundary() {
  return "Pi Agent SDK session integration lives here; MCP gateways remain the tool source of truth.";
}

async function createSdkSession(
  agentType: AgentType,
  customTools: ToolDefinition[],
  onEvent: (event: BookinfoPiEvent) => void,
) {
  const authStorage = AuthStorage.create();
  const modelRegistry = ModelRegistry.create(authStorage);
  const { session } = await createAgentSession({
    authStorage,
    modelRegistry,
    sessionManager: SessionManager.inMemory(process.cwd()),
    tools: customTools.map((tool) => tool.name),
    customTools,
    sessionStartEvent: {
      type: "session_start",
      reason: "startup",
    },
  });

  session.subscribe(onEvent);
  return session;
}

function createListBooksTool() {
  return defineTool({
    name: "list_books",
    label: "List Books",
    description: "List candidate Bookinfo books from mcp-business-gateway legacy/seed sources.",
    parameters: Type.Object({
      query: Type.Optional(Type.String()),
    }),
    async execute(_toolCallId, params, _signal, _onUpdate, _ctx) {
      const result = await callGatewayTool("business", "list_books", params);
      return {
        content: [{ type: "text", text: JSON.stringify(result) }],
        details: result,
      };
    },
  });
}

class MockScriptedBookinfoSession implements BookinfoPiSession {
  constructor(
    private readonly agentType: AgentType,
    private readonly piSession: AgentSession,
    private readonly customTools: ToolDefinition[],
    private readonly listeners: Set<(event: BookinfoPiEvent) => void>,
  ) {}

  subscribe(listener: (event: BookinfoPiEvent) => void) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  async prompt(message: string) {
    if (this.agentType === "business") {
      await this.promptBusiness(message);
      return;
    }
    await this.promptOps(message);
  }

  dispose() {
    this.piSession.dispose();
  }

  private async promptBusiness(message: string) {
    const tool = this.customTools.find((candidate) => candidate.name === "list_books");
    if (!tool) throw new Error("list_books tool is not registered");

    const args = { query: message || undefined };
    this.emit({ type: "tool_execution_start", toolCallId: "mock-list-books", toolName: "list_books", args });
    try {
      const result = await tool.execute(
        "mock-list-books",
        args,
        undefined,
        undefined,
        {} as Parameters<ToolDefinition["execute"]>[4],
      );
      this.emit({
        type: "tool_execution_end",
        toolCallId: "mock-list-books",
        toolName: "list_books",
        result,
        isError: false,
      });

      if (isConfirmationRequired(result.details)) {
        this.emitConfirmation(result.details);
        return;
      }

      for (const chunk of summarizeListBooksResult(result.details)) {
        this.emitText(chunk);
      }
      this.emit({ type: "agent_end", messages: this.piSession.state.messages });
    } catch (error) {
      this.emit({
        type: "tool_execution_end",
        toolCallId: "mock-list-books",
        toolName: "list_books",
        result: { message: error instanceof Error ? error.message : String(error) },
        isError: true,
      });
      this.emitText("暂时无法连接 mcp-business-gateway，agent-harness 已保持工具调用边界，未使用外部图书数据。");
      this.emit({ type: "agent_end", messages: this.piSession.state.messages });
    }
  }

  private async promptOps(message: string) {
    try {
      const result = await callSreAgent(message, this.piSession.sessionId);
      if (isConfirmationRequired(result)) {
        this.emitConfirmation(result);
        return;
      }
      this.emitText(typeof result === "string" ? result : JSON.stringify(result));
      this.emit({ type: "agent_end", messages: this.piSession.state.messages });
    } catch (error) {
      this.emitText(`ops 路由已指向 sre-agent，但当前无法完成调用：${error instanceof Error ? error.message : String(error)}`);
      this.emit({ type: "agent_end", messages: this.piSession.state.messages });
    }
  }

  private emit(event: BookinfoPiEvent) {
    for (const listener of this.listeners) listener(event);
  }

  private emitText(content: string) {
    this.emit({
      type: "message_update",
      assistantMessageEvent: {
        type: "text_delta",
        delta: content,
      },
    } as BookinfoPiEvent);
  }

  private emitConfirmation(result: {
    confirmation_id: string;
    operation?: string;
    args?: unknown;
    diff?: string;
    impact?: string;
  }) {
    this.emit({
      type: "confirmation_required",
      confirmation_id: result.confirmation_id,
      operation: result.operation,
      args: result.args,
      diff: result.diff,
      impact: result.impact,
    });
  }
}

function summarizeListBooksResult(details: unknown) {
  const content = extractContent(details);
  if (Array.isArray(content)) {
    const titles = content
      .map((book) => {
        if (!book || typeof book !== "object") return undefined;
        const candidate = book as { title?: unknown; author?: unknown };
        if (typeof candidate.title !== "string") return undefined;
        return typeof candidate.author === "string" ? `${candidate.title} (${candidate.author})` : candidate.title;
      })
      .filter((title): title is string => Boolean(title));

    if (titles.length > 0) {
      return [`可选图书有 ${titles.length} 本：`, titles.join("；"), "。"];
    }
  }

  return [`已通过 mcp-business-gateway 调用 list_books：${JSON.stringify(details)}`];
}

function extractContent(details: unknown) {
  if (!details || typeof details !== "object") return details;
  if ("content" in details) return (details as { content: unknown }).content;
  if ("result" in details) return extractContent((details as { result: unknown }).result);
  return details;
}
