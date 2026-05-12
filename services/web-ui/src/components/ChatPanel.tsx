import { useRef, useState, type FormEvent } from "react";
import { ConfirmDialog } from "./ConfirmDialog";
import { ToolCard } from "./ToolCard";
import { sendChatMessage, submitConfirmation, type AgentType, type HarnessEvent } from "../lib/wsClient";

type ChatPanelProps = {
  title: string;
  agentType: AgentType;
};

type Message = {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
};

type ToolState = {
  id: string;
  toolName: string;
  status: "running" | "complete" | "error";
  args?: unknown;
};

export function ChatPanel({ title, agentType }: ChatPanelProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [tools, setTools] = useState<ToolState[]>([]);
  const [confirmation, setConfirmation] = useState<Extract<HarnessEvent, { type: "confirmation_required" }> | null>(
    null,
  );
  const [confirmationPending, setConfirmationPending] = useState(false);
  const [confirmationResult, setConfirmationResult] = useState<string>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string>();
  const assistantId = useRef<string>("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const message = String(form.get("message") ?? "").trim();
    if (!message || busy) return;

    const currentAssistantId = crypto.randomUUID();
    assistantId.current = currentAssistantId;
    setBusy(true);
    setError(undefined);
    setTools([]);
    setConfirmation(null);
    setConfirmationResult(undefined);
    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: "user", content: message },
      { id: currentAssistantId, role: "assistant", content: "" },
    ]);
    event.currentTarget.reset();

    try {
      await sendChatMessage(agentType, message, handleHarnessEvent);
    } catch (caught) {
      const detail = caught instanceof Error ? caught.message : String(caught);
      setError(detail);
      appendAssistant(`Request failed: ${detail}`);
    } finally {
      setBusy(false);
    }
  }

  async function handleDecision(approved: boolean) {
    if (!confirmation) return;
    setConfirmationPending(true);
    try {
      const result = await submitConfirmation(confirmation.confirmation_id, approved);
      setConfirmationResult(result.status);
      appendAssistant(`Confirmation ${result.status}.`);
    } catch (caught) {
      const detail = caught instanceof Error ? caught.message : String(caught);
      setConfirmationResult(detail);
    } finally {
      setConfirmationPending(false);
    }
  }

  function handleHarnessEvent(event: HarnessEvent) {
    if (event.type === "delta") {
      appendAssistant(event.content);
      return;
    }
    if (event.type === "tool_call_start") {
      const id = `${event.tool}-${Date.now()}`;
      setTools((current) => [...current, { id, toolName: event.tool, status: "running", args: event.args }]);
      return;
    }
    if (event.type === "tool_call_end") {
      setTools((current) => {
        const next = [...current];
        let index = -1;
        for (let i = next.length - 1; i >= 0; i -= 1) {
          if (!event.tool || next[i].toolName === event.tool) {
            index = i;
            break;
          }
        }
        if (index >= 0) {
          next[index] = { ...next[index], status: event.is_error ? "error" : "complete" };
        }
        return next;
      });
      return;
    }
    if (event.type === "confirmation_required") {
      setConfirmation(event);
      appendAssistant("Operation requires visible confirmation before execution.");
      return;
    }
    if (event.type === "error") {
      setError(event.message);
      appendAssistant(event.message);
    }
  }

  function appendAssistant(content: string) {
    setMessages((current) =>
      current.map((message) =>
        message.id === assistantId.current ? { ...message, content: `${message.content}${content}` } : message,
      ),
    );
  }

  return (
    <section className="chat-panel">
      <header className="panel-header">
        <div>
          <h2>{title}</h2>
          <span>{agentType}</span>
        </div>
        <strong className={busy ? "live" : "idle"}>{busy ? "streaming" : "ready"}</strong>
      </header>
      <div className="message-list">
        {messages.length === 0 ? <p className="empty-state">No messages yet.</p> : null}
        {messages.map((message) => (
          <article key={message.id} className={`message ${message.role}`}>
            <span>{message.role}</span>
            <p>{message.content || (message.role === "assistant" && busy ? "..." : "")}</p>
          </article>
        ))}
      </div>
      {tools.length > 0 ? (
        <div className="tool-list">
          {tools.map((tool) => (
            <ToolCard key={tool.id} toolName={tool.toolName} status={tool.status} args={tool.args} />
          ))}
        </div>
      ) : null}
      {confirmation ? (
        <ConfirmDialog
          request={confirmation}
          pending={confirmationPending}
          result={confirmationResult}
          onDecision={handleDecision}
        />
      ) : null}
      {error ? <p className="error-line">{error}</p> : null}
      <form onSubmit={handleSubmit} className="chat-form">
        <input name="message" placeholder={agentType === "business" ? "推荐一本评论好的书" : "reviews 现在怎么样？"} />
        <button type="submit" disabled={busy}>
          Send
        </button>
      </form>
    </section>
  );
}
