type ConfirmDialogProps = {
  confirmationId: string;
};

export function ConfirmDialog({ confirmationId }: ConfirmDialogProps) {
  return (
    <section className="confirm-box">
      <h2>Confirmation Gate</h2>
      <p>{confirmationId}</p>
      <div className="confirm-actions">
        <button type="button">Approve</button>
        <button type="button">Reject</button>
      </div>
    </section>
  );
}
