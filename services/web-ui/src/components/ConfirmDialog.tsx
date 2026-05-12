import type { HarnessEvent } from "../lib/wsClient";

type ConfirmDialogProps = {
  request: Extract<HarnessEvent, { type: "confirmation_required" }>;
  pending: boolean;
  result?: string;
  onDecision: (approved: boolean) => void;
};

export function ConfirmDialog({ request, pending, result, onDecision }: ConfirmDialogProps) {
  return (
    <section className="confirm-box" role="dialog" aria-label="Confirmation required">
      <div className="confirm-heading">
        <h3>{request.operation ?? "ops action"}</h3>
        <span>{request.confirmation_id}</span>
      </div>
      <dl>
        <dt>Diff</dt>
        <dd>{request.diff ?? "No mutation has been applied."}</dd>
        <dt>Impact</dt>
        <dd>{request.impact ?? "Human approval is required."}</dd>
      </dl>
      <div className="confirm-actions">
        <button type="button" onClick={() => onDecision(true)} disabled={pending}>
          Approve
        </button>
        <button type="button" onClick={() => onDecision(false)} disabled={pending}>
          Reject
        </button>
      </div>
      {result ? <p className="confirm-result">{result}</p> : null}
    </section>
  );
}
