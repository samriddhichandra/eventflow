export function ConfirmDialog({ title, children, busy, onConfirm, onCancel }) {
  return (
    <div className="dialog-backdrop" role="presentation" onMouseDown={(event) => {
      if (event.target === event.currentTarget && !busy) onCancel();
    }}>
      <section className="dialog" role="alertdialog" aria-modal="true" aria-labelledby="dialog-title">
        <span className="dialog-warning material-symbols-outlined" aria-hidden="true">warning</span>
        <h2 id="dialog-title">{title}</h2>
        <div className="dialog-copy">{children}</div>
        <div className="dialog-actions">
          <button className="button button-outline" type="button" onClick={onCancel} disabled={busy}>Keep booking</button>
          <button className="button button-danger" type="button" onClick={onConfirm} disabled={busy}>
            {busy ? 'Cancelling…' : 'Cancel Booking'}
          </button>
        </div>
      </section>
    </div>
  );
}
