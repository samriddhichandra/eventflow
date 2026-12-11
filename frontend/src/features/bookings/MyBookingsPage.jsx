import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog.jsx';
import { EmptyState, ErrorNotice, SuccessNotice } from '../../components/ui/Feedback.jsx';
import { BookingListSkeleton } from '../../components/ui/Skeleton.jsx';
import { bookingService } from './bookingService.js';
import { eventService } from '../events/eventService.js';
import { eventArtwork } from '../events/artwork.js';
import { formatDateTime, formatPrice } from '../../utils/format.js';

function isUpcoming(booking, events, now) {
  const event = events[booking.event_id];
  return event && new Date(event.starts_at).getTime() > now && booking.status === 'confirmed';
}

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [events, setEvents] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [tab, setTab] = useState('upcoming');
  const [cancelTarget, setCancelTarget] = useState(null);
  const [cancelling, setCancelling] = useState(false);
  const [now, setNow] = useState(0);

  const loadBookings = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const customerBookings = await bookingService.list();
      const eventIds = [...new Set(customerBookings.map((booking) => booking.event_id))];
      const eventResults = await Promise.all(eventIds.map(async (eventId) => {
        try { return [eventId, await eventService.get(eventId)]; }
        catch { return [eventId, null]; }
      }));
      setBookings(customerBookings);
      setEvents(Object.fromEntries(eventResults));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const requestTimer = window.setTimeout(() => { loadBookings(); }, 0);
    const clockTimer = window.setTimeout(() => { setNow(Date.now()); }, 0);
    return () => {
      window.clearTimeout(requestTimer);
      window.clearTimeout(clockTimer);
    };
  }, [loadBookings]);

  const upcoming = useMemo(() => bookings.filter((booking) => isUpcoming(booking, events, now)), [bookings, events, now]);
  const past = useMemo(() => bookings.filter((booking) => !isUpcoming(booking, events, now)), [bookings, events, now]);
  const visibleBookings = tab === 'upcoming' ? upcoming : past;

  async function confirmCancellation() {
    if (!cancelTarget) return;
    setCancelling(true);
    setError('');
    try {
      await bookingService.cancel(cancelTarget.id);
      setNotice('Your booking was cancelled and the seats have been returned to availability.');
      setCancelTarget(null);
      await loadBookings();
    } catch (requestError) {
      setError(requestError.message);
      setCancelTarget(null);
    } finally {
      setCancelling(false);
    }
  }

  return (
    <main className="page-wrap page-content">
      <section className="page-heading split-heading">
        <div><p className="eyebrow">Your plans, in one place</p><h1 className="display-title">My Bookings</h1><p className="page-subtitle">Manage your digital passes, reservation details, and ticket history.</p></div>
        <Link to="/events" className="button button-outline"><span className="material-symbols-outlined" aria-hidden="true">explore</span>Browse Events</Link>
      </section>

      <div className="booking-tabs" role="tablist" aria-label="Booking status">
        <button type="button" role="tab" aria-selected={tab === 'upcoming'} className={tab === 'upcoming' ? 'booking-tab selected' : 'booking-tab'} onClick={() => setTab('upcoming')}>Upcoming <span>{upcoming.length}</span></button>
        <button type="button" role="tab" aria-selected={tab === 'past'} className={tab === 'past' ? 'booking-tab selected' : 'booking-tab'} onClick={() => setTab('past')}>Past <span>{past.length}</span></button>
      </div>

      <ErrorNotice message={error} onRetry={loadBookings} />
      {notice && <SuccessNotice><span>{notice}</span><button className="notice-dismiss" type="button" aria-label="Dismiss message" onClick={() => setNotice('')}>×</button></SuccessNotice>}
      {loading ? <BookingListSkeleton label="Loading your bookings" /> : visibleBookings.length === 0 ? (
        <EmptyState title={tab === 'upcoming' ? 'Nothing on your calendar yet' : 'No past bookings'} action={tab === 'upcoming' ? <Link className="button button-primary" to="/events">Explore Events</Link> : null}>
          {tab === 'upcoming' ? 'Find an experience that sounds like you and reserve your tickets.' : 'Completed and cancelled reservations will appear here.'}
        </EmptyState>
      ) : (
        <section className="booking-list" aria-label={`${tab} bookings`}>
          {visibleBookings.map((booking) => {
            const event = events[booking.event_id];
            const canCancel = booking.status === 'confirmed' && event && new Date(event.starts_at).getTime() > now;
            return (
              <article className="booking-card" key={booking.id}>
                <div className="booking-card-art">{event && <img src={eventArtwork(event.category)} alt="" loading="lazy" />}<span className="booking-category">{event?.category || 'Event'}</span></div>
                <div className="booking-card-body">
                  <div className="booking-card-top">
                    <div><span className="booking-reference">Booking #{booking.id}</span><h2>{event?.title || `Event #${booking.event_id}`}</h2></div>
                    <span className={`status-pill ${booking.status === 'confirmed' ? 'status-confirmed' : 'status-cancelled'}`}>{booking.status}</span>
                  </div>
                  <div className="booking-meta-row">
                    <span><span className="material-symbols-outlined" aria-hidden="true">calendar_today</span>{event ? formatDateTime(event.starts_at) : 'Event details unavailable'}</span>
                    {event && <span><span className="material-symbols-outlined" aria-hidden="true">location_on</span>{event.venue}</span>}
                  </div>
                  <div className="booking-card-bottom">
                    <div className="booking-purchase"><span>{booking.quantity} {booking.quantity === 1 ? 'ticket' : 'tickets'} · {formatPrice(booking.ticket_price)} each</span><strong>{formatPrice(booking.total_price)}</strong></div>
                    {canCancel && <button className="button button-outline button-small" type="button" onClick={() => setCancelTarget(booking)}>Cancel Booking</button>}
                  </div>
                </div>
              </article>
            );
          })}
        </section>
      )}

      {cancelTarget && <ConfirmDialog title="Cancel this booking?" busy={cancelling} onCancel={() => setCancelTarget(null)} onConfirm={confirmCancellation}>
        <p>This will return {cancelTarget.quantity} {cancelTarget.quantity === 1 ? 'seat' : 'seats'} to event availability. This action cannot be undone.</p>
      </ConfirmDialog>}
    </main>
  );
}
