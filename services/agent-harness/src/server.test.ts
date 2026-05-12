import assert from "node:assert/strict";
import { createServer } from "node:http";
import { test } from "node:test";
import { createHttpServer } from "./server.js";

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

async function withServer<T>(fn: (baseUrl: string) => Promise<T>) {
  const server = createHttpServer();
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

test("POST /v1/chat/completions routes business requests to productpage-agent A2A first", async () => {
  await withJsonServer(
    async (request) => {
      assert.equal(new URL(request.url).pathname, "/message:send");
      const body = await request.json();
      assert.equal(body.metadata.source, "agent-harness");
      assert.equal(body.message.parts[0].text, "推荐一本评论好的书");
      return Response.json({
        message: {
          role: "agent",
          parts: [{ kind: "text", text: "来自 productpage-agent 的 A2A 回答" }],
        },
      });
    },
    async (productpageUrl) => {
      const previous = process.env.PRODUCTPAGE_AGENT_URL;
      process.env.PRODUCTPAGE_AGENT_URL = productpageUrl;
      try {
        await withServer(async (baseUrl) => {
          const response = await fetch(`${baseUrl}/v1/chat/completions`, {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify({
              agent_type: "business",
              messages: [{ role: "user", content: "推荐一本评论好的书" }],
            }),
          });

          assert.equal(response.status, 200);
          const body = await response.json();
          assert.equal(body.choices[0].message.content, "来自 productpage-agent 的 A2A 回答");
        });
      } finally {
        if (previous === undefined) {
          delete process.env.PRODUCTPAGE_AGENT_URL;
        } else {
          process.env.PRODUCTPAGE_AGENT_URL = previous;
        }
      }
    },
  );
});

test("POST /v1/chat/completions streams delta and done for business requests", async () => {
  await withServer(async (baseUrl) => {
    const response = await fetch(`${baseUrl}/v1/chat/completions`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        agent_type: "business",
        stream: true,
        messages: [{ role: "user", content: "列出可选图书" }],
      }),
    });

    assert.equal(response.status, 200);
    assert.equal(response.headers.get("content-type")?.startsWith("text/event-stream"), true);
    const text = await response.text();
    assert.match(text, /data: \{"type":"delta"/);
    assert.match(text, /data: \{"type":"done"\}/);
  });
});

test("business stream emits tool call lifecycle before delta and done", async () => {
  await withJsonServer(
    async () =>
      Response.json({
        message: {
          role: "agent",
          parts: [{ kind: "text", text: "A2A business answer" }],
        },
      }),
    async (productpageUrl) => {
      const previous = process.env.PRODUCTPAGE_AGENT_URL;
      process.env.PRODUCTPAGE_AGENT_URL = productpageUrl;
      try {
        await withServer(async (baseUrl) => {
          const response = await fetch(`${baseUrl}/v1/chat/completions`, {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify({
              agent_type: "business",
              stream: true,
              messages: [{ role: "user", content: "列出可选图书" }],
            }),
          });

          const events = parseSse(await response.text());
          assert.deepEqual(
            events.map((event) => event.type),
            ["tool_call_start", "tool_call_end", "delta", "done"],
          );
          assert.equal(events[1].is_error, false);
        });
      } finally {
        if (previous === undefined) {
          delete process.env.PRODUCTPAGE_AGENT_URL;
        } else {
          process.env.PRODUCTPAGE_AGENT_URL = previous;
        }
      }
    },
  );
});

test("POST /v1/chat/completions rejects unsupported agent types", async () => {
  await withServer(async (baseUrl) => {
    const response = await fetch(`${baseUrl}/v1/chat/completions`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        agent_type: "reviews",
        stream: true,
        messages: [{ role: "user", content: "hello" }],
      }),
    });

    assert.equal(response.status, 400);
    assert.deepEqual(await response.json(), {
      error: "invalid_agent_type",
      message: "agent_type must be business or ops",
    });
  });
});

test("confirmation_required events stop the SSE stream before execution continues", async () => {
  await withServer(async (baseUrl) => {
    const response = await fetch(`${baseUrl}/v1/chat/completions`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        agent_type: "ops",
        stream: true,
        messages: [{ role: "user", content: "请把 reviews traffic 切到 v2" }],
      }),
    });

    assert.equal(response.status, 200);
    const text = await response.text();
    assert.match(text, /data: \{"type":"confirmation_required"/);
    assert.doesNotMatch(text, /"type":"done"/);
  });
});

test("POST /v1/confirmations/:id returns applied or rejected", async () => {
  await withServer(async (baseUrl) => {
    const approved = await fetch(`${baseUrl}/v1/confirmations/c-1`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ approved: true }),
    });
    const rejected = await fetch(`${baseUrl}/v1/confirmations/c-2`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ approved: false }),
    });

    assert.deepEqual(await approved.json(), { confirmation_id: "c-1", status: "applied" });
    assert.deepEqual(await rejected.json(), { confirmation_id: "c-2", status: "rejected" });
  });
});

function parseSse(text: string) {
  return text
    .split(/\n\n/)
    .map((block) => block.trim())
    .filter(Boolean)
    .map((block) => {
      const line = block.split(/\n/).find((candidate) => candidate.startsWith("data: "));
      assert(line);
      return JSON.parse(line.slice("data: ".length));
    });
}
