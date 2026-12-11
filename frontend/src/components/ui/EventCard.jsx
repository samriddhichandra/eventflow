import { Link } from 'react-router-dom';
import { eventArtwork } from '../../features/events/artwork.js';
import { formatDateTime, formatPrice } from '../../utils/format.js';

export function EventCard({ event }) {
  const soldOut = event.available_seats <= 0;
  return (
    <article className="event-card">
      <Link to={`/events/${event.id}`} className="event-art-link" aria-label={`View ${event.title}`}>
        <img className={`event-art${soldOut ? ' sold-out-art' : ''}`} src={eventArtwork(event.category)} alt="" loading="lazy" />
        <span className="category-pill">{event.category}</span>
        {soldOut && <span className="sold-out-pill">Sold out</span>}
      </Link>
      <div className="event-card-content">
        <div className="event-card-heading">
          <h2><Link to={`/events/${event.id}`}>{event.title}</Link></h2>
          <p className="event-date"><span className="material-symbols-outlined" aria-hidden="true">calendar_today</span>{formatDateTime(event.starts_at)}</p>
          <p className="event-venue"><span className="material-symbols-outlined" aria-hidden="true">location_on</span>{event.venue}</p>
        </div>
        <div className="event-card-bottom">
          <strong className="price">{formatPrice(event.ticket_price)}</strong>
          <span className={soldOut ? 'seat-chip seat-empty' : 'seat-chip'}>
            {soldOut ? '0 seats left' : `${event.available_seats} seats left`}
          </span>
        </div>
        <Link to={`/events/${event.id}`} className="button button-outline event-card-action">View Details</Link>
      </div>
    </article>
  );
}
