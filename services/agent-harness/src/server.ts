import { randomUUID } from "node:crypto";
import { createServer, IncomingMessage, ServerResponse } from "node:http";
import { fileURLToPath } from "node:url";
import { URL } from "node:url";
import { a2aBaseUrlFor, callA2aAgent, extractA2aText } from "./a2aClient.js";
import { guardDestructiveText } from "./confirmGate.js";
import { callGatewayTool } from "./mcpToolAdapter.js";
import { mapPiEventToSse, sendSse, writeSseHeaders } from "./sse.js";
import { createSessionResponse, getOrCreatePiSession, isAgentType } from "./session.js";

const port = Number(process.env.PORT ?? 8080);

async function readJson(req: IncomingMessage) {
  const chunks: Buffer[] = [];
  for await (const chunk of req) {
    chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
  }
  if (chunks.length === 0) return {};
  return JSON.parse(Buffer.concat(chunks).toString("utf8"));
}

function sendJson(res: ServerResponse, status: number, body: unknown) {
  res.writeHead(status, { "content-type": "application/json", ...corsHeaders() });
  res.end(JSON.stringify(body));
}

export function createHttpServer() {
  return createServer(async (req, res) => {
  const url = new URL(req.url ?? "/", `http://${req.headers.host ?? "localhost"}`);

  if (req.method === "OPTIONS") {
    res.writeHead(204, corsHeaders());
    return res.end();
  }

  if (req.method === "GET" && url.pathname === "/health") {
    return sendJson(res, 200, { status: "ok", service: "agent-harness" });
  }

  if (req.method === "POST" && url.pathname === "/v1/sessions") {
    const body = await readJson(req);
    if (!isAgentType(body.agent_type)) {
      return sendJson(res, 400, {
        error: "invalid_agent_type",
        message: "agent_type must be business or ops",
      });
    }
    return sendJson(res, 200, createSessionResponse(body.agent_type, body.user_label));
  }

  if (req.method === "POST" && url.pathname === "/v1/chat/completions") {
    const body = await readJson(req);
    if (!isAgentType(body.agent_type)) {
      return sendJson(res, 400, {
        error: "invalid_agent_type",
        message: "agent_type must be business or ops",
      });
    }
    const agentType = body.agent_type;
    const lastMessage = getLastMessageText(body.messages);
    const confirmation = guardDestructiveText(agentType, String(lastMessage));
    if (body.stream === true) {
      writeSseHeaders(res);
      if (confirmation) {
        sendSse(res, confirmation);
        return res.end();
      }

      if (agentType === "business") {
        try {
          sendSse(res, { type: "tool_call_start", tool: "a2a.productpage.message:send" });
          const content = await callBusinessA2a(String(lastMessage), body.session_id);
          sendSse(res, { type: "tool_call_end", tool: "a2a.productpage.message:send", is_error: false });
          sendSse(res, { type: "delta", content });
          sendSse(res, { type: "done" });
          return res.end();
        } catch {
          sendSse(res, { type: "tool_call_end", tool: "a2a.productpage.message:send", is_error: true });
        }
      }

      try {
        const { session } = await getOrCreatePiSession({
          agentType,
          sessionId: body.session_id,
          model: body.model,
        });
        const unsubscribe = session.subscribe((event) => {
          const sseEvent = mapPiEventToSse(event);
          if (!sseEvent) return;
          sendSse(res, sseEvent);
          if (sseEvent.type === "done" || sseEvent.type === "confirmation_required") {
            unsubscribe();
            res.end();
          }
        });
        await session.prompt(String(lastMessage));
      } catch (error) {
        sendSse(res, {
          type: "error",
          message: error instanceof Error ? error.message : String(error),
        });
        res.end();
      }
      return;
    }

    if (confirmation) return sendJson(res, 200, confirmation);

    if (agentType === "business") {
      const content = await callBusinessAgentWithFallback(String(lastMessage), body.session_id);
      return sendJson(res, 200, createChatCompletion(body.model, content, body.session_id));
    }

    if (agentType === "ops") {
      const content = await callOpsAgentWithFallback(String(lastMessage), body.session_id);
      return sendJson(res, 200, createChatCompletion(body.model, content, body.session_id));
    }

    return sendJson(res, 200, {
      ...createChatCompletion(
        body.model,
        `Mock ${agentType} response. MCP wiring will be implemented in the next milestone.`,
        body.session_id,
      ),
    });
  }

  if (req.method === "POST" && url.pathname.startsWith("/v1/confirmations/")) {
    const confirmationId = url.pathname.split("/").at(-1);
    const body = await readJson(req);
    return sendJson(res, 200, {
      confirmation_id: confirmationId,
      status: body.approved ? "applied" : "rejected",
    });
  }

  return sendJson(res, 404, { error: "not_found" });
});
}

function createChatCompletion(model: unknown, content: string, sessionId?: string) {
  return {
    id: `chatcmpl-${randomUUID()}`,
    model: typeof model === "string" ? model : "mock:scripted",
    object: "chat.completion",
    session_id: sessionId,
    choices: [
      {
        index: 0,
        message: {
          role: "assistant",
          content,
        },
        finish_reason: "stop",
      },
    ],
  };
}

function getLastMessageText(messages: unknown) {
  if (!Array.isArray(messages)) return "";
  const content = messages.at(-1)?.content;
  if (typeof content === "string") return content;
  if (Array.isArray(content)) {
    return content
      .map((part) => {
        if (typeof part === "string") return part;
        if (part && typeof part === "object" && "text" in part) {
          return String((part as { text?: unknown }).text ?? "");
        }
        return "";
      })
      .join("");
  }
  return "";
}

function corsHeaders() {
  return {
    "access-control-allow-origin": "*",
    "access-control-allow-methods": "GET,POST,OPTIONS",
    "access-control-allow-headers": "content-type,authorization",
  };
}

async function callBusinessA2a(message: string, sessionId?: string) {
  const response = await callA2aAgent(a2aBaseUrlFor("productpage"), {
    text: message,
    sessionId,
    source: "agent-harness",
  });
  const content = extractA2aText(response);
  if (content) return content;
  return JSON.stringify(response);
}

async function callBusinessAgentWithFallback(message: string, sessionId?: string) {
  try {
    return await callBusinessA2a(message, sessionId);
  } catch {
    return callBusinessMcpFallback(message);
  }
}

async function callBusinessMcpFallback(message: string) {
  try {
    const result = await callGatewayTool("business", "list_books", { query: message || undefined });
    return formatListBooksFallback(result);
  } catch (error) {
    return `业务 A2A 路由暂不可用，mcp-business-gateway list_books 降级也失败：${
      error instanceof Error ? error.message : String(error)
    }`;
  }
}

async function callOpsAgentWithFallback(message: string, sessionId?: string) {
  try {
    const response = await callA2aAgent(a2aBaseUrlFor("sre"), {
      text: message,
      sessionId,
      source: "agent-harness",
    });
    const content = extractA2aText(response);
    if (content) return content;
    return JSON.stringify(response);
  } catch {
    return "ops 路由仍保留 /v1/run 兼容路径；流式请求会通过 Pi session 调用 sre-agent，写操作继续由 harness confirmation gate 拦截。";
  }
}

function formatListBooksFallback(details: unknown) {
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
      return `productpage-agent A2A 暂不可用，已降级通过 mcp-business-gateway list_books 获取 ${titles.length} 本书：${titles.join("；")}。`;
    }
  }
  return `productpage-agent A2A 暂不可用，已降级调用 mcp-business-gateway list_books：${JSON.stringify(details)}`;
}

function extractContent(details: unknown): unknown {
  if (!details || typeof details !== "object") return details;
  if ("content" in details) return (details as { content: unknown }).content;
  if ("result" in details) return extractContent((details as { result: unknown }).result);
  return details;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  createHttpServer().listen(port, () => {
    console.log(`agent-harness listening on ${port}`);
  });
}
