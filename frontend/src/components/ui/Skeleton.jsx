function SkeletonBlock({ className = '', ...props }) {
  return <span className={`skeleton ${className}`.trim()} aria-hidden="true" {...props} />;
}

export function SkeletonText({ lines = 2, className = '' }) {
  return (
    <span className={`skeleton-text ${className}`.trim()} aria-hidden="true">
      {Array.from({ length: lines }, (_, index) => <SkeletonBlock key={index} className={`skeleton-line${index === lines - 1 ? ' skeleton-line-short' : ''}`} />)}
    </span>
  );
}

export function SkeletonAvatar({ size = 'md', className = '' }) {
  return <SkeletonBlock className={`skeleton-avatar skeleton-avatar-${size} ${className}`.trim()} />;
}

export function SkeletonMedia({ className = '' }) {
  return <SkeletonBlock className={`skeleton-media ${className}`.trim()} />;
}

export function SkeletonStatCard() {
  return <article className="metric-card skeleton-stat" aria-hidden="true"><SkeletonBlock className="skeleton-line skeleton-stat-label" /><SkeletonBlock className="skeleton-line skeleton-stat-value" /></article>;
}

export function EventGridSkeleton({ count = 6, label = 'Loading upcoming events' }) {
  return (
    <div className="event-grid-skeleton-wrap" role="status" aria-label={label}>
      <span className="sr-only">{label}</span>
      <section className="event-grid" aria-hidden="true">
        {Array.from({ length: count }, (_, index) => (
          <article className="event-card event-card-skeleton" key={index}>
            <SkeletonMedia className="event-skeleton-media" />
            <div className="event-card-content">
              <div className="event-card-heading"><SkeletonBlock className="skeleton-pill" /><SkeletonBlock className="skeleton-line skeleton-event-title" /><SkeletonBlock className="skeleton-line" /><SkeletonBlock className="skeleton-line skeleton-line-short" /></div>
              <div className="event-card-bottom"><SkeletonBlock className="skeleton-line skeleton-price" /><SkeletonBlock className="skeleton-pill skeleton-seats" /></div>
              <SkeletonBlock className="skeleton-control" />
            </div>
          </article>
        ))}
      </section>
    </div>
  );
}

export function BookingListSkeleton({ count = 2, label = 'Loading bookings' }) {
  return (
    <div className="booking-list-skeleton" role="status" aria-label={label}>
      <span className="sr-only">{label}</span>
      {Array.from({ length: count }, (_, index) => (
        <article className="booking-card booking-card-skeleton" aria-hidden="true" key={index}>
          <SkeletonMedia className="booking-skeleton-media" />
          <div className="booking-card-body">
            <div className="booking-card-top"><div className="skeleton-booking-title"><SkeletonBlock className="skeleton-line skeleton-reference" /><SkeletonBlock className="skeleton-line skeleton-event-title" /></div><SkeletonBlock className="skeleton-pill skeleton-status" /></div>
            <div className="skeleton-booking-meta"><SkeletonBlock className="skeleton-line" /><SkeletonBlock className="skeleton-line skeleton-line-short" /></div>
            <div className="booking-card-bottom"><SkeletonText lines={2} className="skeleton-booking-price" /><SkeletonBlock className="skeleton-control skeleton-cancel" /></div>
          </div>
        </article>
      ))}
    </div>
  );
}
