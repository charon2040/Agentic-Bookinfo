import type { FormEvent } from "react";
import { sendChatMessage } from "../lib/wsClient";

type ChatPanelProps = {
  title: string;
  agentType: "business" | "ops";
};

export function ChatPanel({ title, agentType }: ChatPanelProps) {
  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const message = String(form.get("message") ?? "").trim();
    if (!message) return;
    await sendChatMessage(agentType, message);
    event.currentTarget.reset();
  }

  return (
    <section className="chat-panel">
      <h2>{title}</h2>
      <div className="message-list">
        <p className="empty-state">No messages yet.</p>
      </div>
      <form onSubmit={handleSubmit} className="chat-form">
        <input name="message" placeholder="Ask Bookinfo..." />
        <button type="submit">Send</button>
      </form>
    </section>
  );
}
