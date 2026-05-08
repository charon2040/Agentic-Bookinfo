import { ChatPanel } from "./components/ChatPanel";
import { ConfirmDialog } from "./components/ConfirmDialog";
import { ToolCard } from "./components/ToolCard";

export function App() {
  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <h1>Agentic-Bookinfo</h1>
          <p>Business and SRE conversations over the Bookinfo demo.</p>
        </div>
      </header>
      <section className="workspace">
        <ChatPanel title="Business" agentType="business" />
        <ChatPanel title="Ops" agentType="ops" />
      </section>
      <aside className="inspector">
        <ToolCard toolName="productpage_compose" status="ready" />
        <ConfirmDialog confirmationId="demo-confirmation" />
      </aside>
    </main>
  );
}
