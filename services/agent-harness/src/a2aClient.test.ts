import assert from "node:assert/strict";
import { createServer } from "node:http";
import { test } from "node:test";
import { callA2aAgent, extractA2aText } from "./a2aClient.js";

async function withJsonServer<T>(
  handler: (request: Request) => Promise<Response> | Response,
  fn: (baseUrl: string) => Promise<T>,
) {
  const server = createServer(async (req, res) => {
    const chunks: Buffer[] = [];
    for await (const chunk of req) chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
    const request = new Request(`http://127.0.0.1${req.url ?? "/"}`, {
      method: req.method,
      headers: req.headers as HeadersInit,
      body: chunks.length > 0 ? Buffer.concat(chunks) : undefined,
    });
    const response = await handler(request);
    res.writeHead(response.status, Object.fromEntries(response.headers.entries()));
    res.end(await response.text());
  });

  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  assert(address && typeof address === "object");
  try {
    return await fn(`http://127.0.0.1:${address.port}`);
  } finally {
    await new Promise<void>((resolve, reject) => {
      server.close((error) => (error ? reject(error) : resolve()));
    });
  }
}

test("callA2aAgent sends a text part and returns the agent response", async () => {
  await withJsonServer(
    async (request) => {
      assert.equal(new URL(request.url).pathname, "/message:send");
      const body = await request.json();
      assert.equal(body.message.role, "user");
      assert.deepEqual(body.message.parts, [{ kind: "text", text: "列出可选图书" }]);
      assert.equal(body.metadata.session_id, "s-1");
      assert.equal(body.metadata.source, "agent-harness");
      return Response.json({
        message: {
          role: "agent",
          parts: [{ kind: "text", text: "A2A productpage response" }],
        },
        artifacts: [{ name: "source", content: { source: "productpage-agent" } }],
      });
    },
    async (baseUrl) => {
      const result = await callA2aAgent(baseUrl, {
        text: "列出可选图书",
        sessionId: "s-1",
        source: "agent-harness",
      });

      assert.equal(extractA2aText(result), "A2A productpage response");
      assert.equal(result.artifacts?.[0]?.name, "source");
    },
  );
});
