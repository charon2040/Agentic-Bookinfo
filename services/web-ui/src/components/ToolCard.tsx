type ToolCardProps = {
  toolName: string;
  status: string;
};

export function ToolCard({ toolName, status }: ToolCardProps) {
  return (
    <section className="tool-card">
      <span>{status}</span>
      <strong>{toolName}</strong>
    </section>
  );
}
