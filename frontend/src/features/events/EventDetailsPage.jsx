import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ErrorNotice, LoadingBlock, SuccessNotice } from '../../components/ui/Feedback.jsx';
import { bookingService } from '../bookings/bookingService.js';
import { eventArtwork } from './artwork.js';
import { eventService } from './eventService.js';
import { formatDateTime, formatPrice } from '../../utils/format.js';

export default function EventDetailsPage() {
  const { eventId } = useParams();
  const [event, setEvent] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(null);
  const [now, setNow] = useState(() => Date.now());

  const loadEvent = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setEvent(await eventService.get(eventId));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, [eventId]);

  useEffect(() => {
    const timer = window.setTimeout(() => { loadEvent(); }, 0);
    return () => window.clearTimeout(timer);
  }, [loadEvent]);

  useEffect(() => {
    if (!event) return undefined;
    const startsAt = new Date(event.starts_at).getTime();
    if (!Number.isFinite(startsAt) || startsAt <= now) return undefined;

    const maxTimeout = 2_147_483_647;
    const timer = window.setTimeout(
      () => setNow(Date.now()),
      Math.min(startsAt - now + 1, maxTimeout),
    );
    return () => window.clearTimeout(timer);
  }, [event, now]);

  async function bookTickets() {
    setBusy(true);
    setError('');
    setSuccess(null);
    try {
      const booking = await bookingService.create(event.id, quantity);
      setSuccess(booking);
      setEvent((current) => ({ ...current, available_seats: current.available_seats - quantity }));
    } catch (requestError) {
      setError(requestError.message);
      if (requestError.message.includes('seats')) await loadEvent();
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <main className="page-wrap page-content"><LoadingBlock label="Loading event details" /></main>;
  if (error && !event) return <main className="page-wrap page-content"><ErrorNotice message={error} onRetry={loadEvent} /><Link className="text-link" to="/events">Back to events</Link></main>;
  if (!event) return null;

  const soldOut = event.available_seats <= 0;
  const eventStarted = new Date(event.starts_at).getTime() <= now;
  const total = Number(event.ticket_price) * quantity;
  return (
    <main className="page-wrap page-content detail-page">
      <Link className="back-link" to="/events"><span className="material-symbols-outlined" aria-hidden="true">arrow_back</span>Back to Explore</Link>
      <div className="detail-layout">
        <div className="detail-main">
          <div className="detail-art-wrap">
            <img className="detail-art" src={eventArtwork(event.category)} alt="" />
            <span className="category-pill">{event.category}</span>
          </div>
          <div className="detail-title-row">
            <div><p className="eyebrow">An EventFlow experience</p><h1 className="display-title">{event.title}</h1></div>
          </div>
          <div className="detail-meta-grid">
            <div className="detail-meta"><span className="meta-icon material-symbols-outlined" aria-hidden="true">calendar_today</span><div><span className="meta-label">Date &amp; time</span><strong>{formatDateTime(event.starts_at)}</strong></div></div>
            <div className="detail-meta"><span className="meta-icon material-symbols-outlined" aria-hidden="true">location_on</span><div><span className="meta-label">Venue</span><strong>{event.venue}</strong></div></div>
            <div className="detail-meta"><span className="meta-icon material-symbols-outlined" aria-hidden="true">confirmation_number</span><div><span className="meta-label">Availability</span><strong>{soldOut ? 'Sold out' : `${event.available_seats} seats remaining`}</strong></div></div>
          </div>
          <section className="description-panel">
            <h2>About this event</h2>
            <p>{event.description || `Join us at ${event.venue} for ${event.title}. Reserve your tickets early to secure your place.`}</p>
          </section>
        </div>

        <aside className="booking-panel" aria-label="Book tickets">
          <div className="booking-panel-heading"><span className="eyebrow">Your reservation</span><h2>Make it a date.</h2><p>Choose how many tickets you need.</p></div>
          <ErrorNotice message={error} />
          {success && <SuccessNotice>
            <div className="success-booking"><strong>Tickets reserved.</strong><span>{success.quantity} × {formatPrice(success.ticket_price)} · {formatPrice(success.total_price)}</span><Link to="/bookings">View your bookings</Link></div>
          </SuccessNotice>}
          <div className="quantity-control">
            <div><strong>General admission</strong><span>{formatPrice(event.ticket_price)} / ticket</span></div>
            <div className="stepper" aria-label="Ticket quantity">
              <button type="button" aria-label="Remove one ticket" disabled={quantity <= 1 || busy} onClick={() => setQuantity((count) => count - 1)}>−</button>
              <output aria-live="polite">{quantity}</output>
              <button type="button" aria-label="Add one ticket" disabled={quantity >= event.available_seats || busy} onClick={() => setQuantity((count) => count + 1)}>+</button>
            </div>
          </div>
          <div className="price-breakdown"><span>Subtotal</span><strong>{formatPrice(total)}</strong></div>
          <div className="price-breakdown"><span>Taxes &amp; fees</span><span>Included</span></div>
          <div className="price-total"><span>Total</span><strong>{formatPrice(total)}</strong></div>
          <button className="button button-primary booking-submit" type="button" disabled={soldOut || busy || eventStarted} onClick={bookTickets}>
            {busy ? 'Reserving tickets…' : eventStarted ? 'Event has started' : soldOut ? 'Sold Out' : 'Book Tickets'}
          </button>
          <p className="booking-note"><span className="material-symbols-outlined" aria-hidden="true">lock</span> Your reservation is confirmed securely by EventFlow.</p>
        </aside>
      </div>
    </main>
  );
}
