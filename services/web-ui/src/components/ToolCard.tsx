type ToolCardProps = {
  toolName: string;
  status: "running" | "complete" | "error";
  args?: unknown;
};

export function ToolCard({ toolName, status, args }: ToolCardProps) {
  return (
    <div className={`tool-card ${status}`}>
      <span className="status-dot" />
      <strong>{toolName}</strong>
      <span className="tool-status">{status}</span>
      {args ? <code>{JSON.stringify(args)}</code> : null}
    </div>
  );
}
