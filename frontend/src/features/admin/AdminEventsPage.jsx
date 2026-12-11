import { useCallback, useEffect, useMemo, useState } from 'react';
import { EventForm } from './EventForm.jsx';
import { eventService } from '../events/eventService.js';
import { ErrorNotice, EmptyState, SuccessNotice } from '../../components/ui/Feedback.jsx';
import { SkeletonStatCard } from '../../components/ui/Skeleton.jsx';
import { formatDateTime, formatPrice } from '../../utils/format.js';

export default function AdminEventsPage() {
  const [events, setEvents] = useState([]);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All Categories');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [formError, setFormError] = useState('');
  const [notice, setNotice] = useState('');
  const [editing, setEditing] = useState(null);
  const [formOpen, setFormOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [busyId, setBusyId] = useState(null);
  const [now, setNow] = useState(0);

  const loadEvents = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setEvents(await eventService.list({ upcoming: false, limit: 100 }));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const requestTimer = window.setTimeout(() => { loadEvents(); }, 0);
    const clockTimer = window.setTimeout(() => { setNow(Date.now()); }, 0);
    return () => {
      window.clearTimeout(requestTimer);
      window.clearTimeout(clockTimer);
    };
  }, [loadEvents]);

  const filtered = useMemo(() => events.filter((event) => {
    const matchesSearch = `${event.title} ${event.venue}`.toLowerCase().includes(search.trim().toLowerCase());
    return matchesSearch && (category === 'All Categories' || event.category === category);
  }), [events, search, category]);

  const metrics = useMemo(() => {
    const capacity = events.reduce((sum, event) => sum + event.total_seats, 0);
    const available = events.reduce((sum, event) => sum + event.available_seats, 0);
    const sold = capacity - available;
    return {
      count: events.length,
      available,
      sold,
      occupancy: capacity ? `${((sold / capacity) * 100).toFixed(1)}%` : '0%',
    };
  }, [events]);

  async function saveEvent(values) {
    setSaving(true);
    setFormError('');
    try {
      if (editing) await eventService.update(editing.id, values);
      else await eventService.create(values);
      setNotice(editing ? 'Event updated.' : 'Event published to the catalog.');
      setFormOpen(false);
      setEditing(null);
      await loadEvents();
    } catch (requestError) {
      setFormError(requestError.message);
    } finally {
      setSaving(false);
    }
  }

  async function addSeats(event) {
    setBusyId(event.id);
    setError('');
    try {
      await eventService.update(event.id, { total_seats: event.total_seats + 10 });
      setNotice('Added 10 seats to event capacity.');
      await loadEvents();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusyId(null);
    }
  }

  async function deleteEvent(event) {
    if (!window.confirm(`Delete “${event.title}”? This cannot be undone.`)) return;
    setBusyId(event.id);
    setError('');
    try {
      await eventService.remove(event.id);
      setNotice('Event removed from the catalog.');
      await loadEvents();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusyId(null);
    }
  }

  function openCreate() {
    setEditing(null);
    setFormError('');
    setFormOpen(true);
  }

  function openEdit(event) {
    setEditing(event);
    setFormError('');
    setFormOpen(true);
  }

  return (
    <main className="page-wrap page-content admin-page">
      <section className="page-heading split-heading">
        <div><p className="eyebrow">Admin workspace</p><h1 className="display-title">Event Operations</h1><p className="page-subtitle">Manage the catalog and keep event capacity current.</p></div>
        <button className="button button-primary" type="button" onClick={openCreate}><span className="material-symbols-outlined" aria-hidden="true">add</span>Create Event</button>
      </section>

      <section className="metric-grid" aria-label="Event capacity metrics" aria-busy={loading}>
        {loading ? Array.from({ length: 4 }, (_, index) => <SkeletonStatCard key={index} />) : <>
          <Metric label="Catalog Events" value={metrics.count} />
          <Metric label="Tickets Sold" value={metrics.sold} />
          <Metric label="Seats Available" value={metrics.available} />
          <Metric label="Average Occupancy" value={metrics.occupancy} accent />
        </>}
      </section>

      {notice && <SuccessNotice><span>{notice}</span><button className="notice-dismiss" type="button" aria-label="Dismiss message" onClick={() => setNotice('')}>×</button></SuccessNotice>}
      <ErrorNotice message={error} onRetry={loadEvents} />

      <section className="admin-table-panel" aria-label="Event catalog management">
        <div className="table-toolbar">
          <label className="search-field admin-search"><span className="material-symbols-outlined" aria-hidden="true">search</span><input type="search" placeholder="Filter by event name or venue" value={search} onChange={(e) => setSearch(e.target.value)} aria-label="Search events" /></label>
          <label className="sr-only" htmlFor="admin-category">Filter by category</label>
          <select id="admin-category" value={category} onChange={(e) => setCategory(e.target.value)} className="table-select"><option>All Categories</option>{['Technology', 'Music', 'Business', 'Art', 'Sports'].map((item) => <option key={item}>{item}</option>)}</select>
        </div>
        {loading ? <div className="admin-table-skeleton" role="status" aria-label="Loading event catalog"><span className="sr-only">Loading event catalog</span>{Array.from({ length: 5 }, (_, index) => <div className="admin-skeleton-row" key={index} aria-hidden="true"><i /><i /><i /><i /><i /></div>)}</div> : filtered.length === 0 ? (
          <EmptyState title={events.length ? 'No matching events' : 'Your event catalog is empty'} action={!events.length ? <button className="button button-primary" type="button" onClick={openCreate}>Create Event</button> : null}>
            {events.length ? 'Try another search or category.' : 'Create an event to publish it to EventFlow.'}
          </EmptyState>
        ) : (
          <div className="table-scroll"><table className="event-table">
            <thead><tr><th>Event</th><th>Category</th><th>Date &amp; venue</th><th>Price</th><th>Capacity</th><th>Status</th><th><span className="sr-only">Actions</span></th></tr></thead>
            <tbody>{filtered.map((event) => {
              const sold = event.total_seats - event.available_seats;
              const occupancy = event.total_seats ? Math.round((sold / event.total_seats) * 100) : 0;
              const past = now > 0 && new Date(event.starts_at).getTime() <= now;
              return (
                <tr key={event.id}>
                  <td className="event-name-cell"><strong>{event.title}</strong><span>#{event.id}</span></td>
                  <td><span className="category-pill table-category">{event.category}</span></td>
                  <td><strong>{formatDateTime(event.starts_at)}</strong><span className="table-secondary">{event.venue}</span></td>
                  <td className="numeric-cell">{formatPrice(event.ticket_price)}</td>
                  <td className="capacity-cell"><div><strong>{sold} / {event.total_seats}</strong><span>{occupancy}%</span></div><span className="capacity-track"><span style={{ width: `${occupancy}%` }} /></span></td>
                  <td><span className={`status-pill ${past ? 'status-cancelled' : event.available_seats === 0 ? 'status-soldout' : 'status-confirmed'}`}>{past ? 'Past' : event.available_seats === 0 ? 'Sold out' : 'Active'}</span></td>
                  <td><div className="row-actions">
                    {!past && <button className="button button-outline button-small" type="button" disabled={busyId === event.id} onClick={() => addSeats(event)}>+10 Seats</button>}
                    <button className="icon-button table-action" type="button" aria-label={`Edit ${event.title}`} onClick={() => openEdit(event)}><span className="material-symbols-outlined" aria-hidden="true">edit</span></button>
                    <button className="icon-button table-action delete-action" type="button" aria-label={`Delete ${event.title}`} disabled={busyId === event.id} onClick={() => deleteEvent(event)}><span className="material-symbols-outlined" aria-hidden="true">delete</span></button>
                  </div></td>
                </tr>
              );
            })}</tbody>
          </table></div>
        )}
      </section>
      {formOpen && <EventForm event={editing} busy={saving} error={formError} onClose={() => { if (!saving) setFormOpen(false); }} onSave={saveEvent} />}
    </main>
  );
}

function Metric({ label, value, accent = false }) {
  return <article className="metric-card"><span>{label}</span><strong className={accent ? 'metric-accent' : ''}>{value}</strong></article>;
}
