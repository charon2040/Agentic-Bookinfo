import { ChatPanel } from "./components/ChatPanel";

export function App() {
  return (
    <main className="app-shell">
      <header className="topbar">
        <h1>Agentic-Bookinfo</h1>
      </header>
      <section className="workspace">
        <ChatPanel title="Business" agentType="business" />
        <ChatPanel title="Ops" agentType="ops" />
      </section>
    </main>
  );
}
