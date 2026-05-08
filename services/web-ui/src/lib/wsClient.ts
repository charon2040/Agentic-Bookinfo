const harnessUrl = import.meta.env.VITE_HARNESS_URL ?? "http://localhost:8080";

export async function sendChatMessage(agentType: "business" | "ops", content: string) {
  await fetch(`${harnessUrl}/v1/chat/completions`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      model: "mock:scripted",
      stream: false,
      agent_type: agentType,
      messages: [{ role: "user", content }],
    }),
  });
}
