export function LoadingPage({ label = 'Loading' }) {
  return (
    <main className="loading-page" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      <span>{label}…</span>
    </main>
  );
}

export function LoadingBlock({ label = 'Loading events' }) {
  return (
    <div className="loading-block" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />{label}…
    </div>
  );
}

export function ErrorNotice({ message, onRetry }) {
  if (!message) return null;
  return (
    <div className="notice notice-error" role="alert">
      <div><strong>Something went wrong.</strong><p>{message}</p></div>
      {onRetry && <button className="text-button" type="button" onClick={onRetry}>Try again</button>}
    </div>
  );
}

export function EmptyState({ title, children, action }) {
  return (
    <section className="empty-state">
      <span className="material-symbols-outlined empty-icon" aria-hidden="true">event_busy</span>
      <h2>{title}</h2>
      {children && <p>{children}</p>}
      {action}
    </section>
  );
}

export function SuccessNotice({ children }) {
  return <div className="notice notice-success" role="status">{children}</div>;
}
