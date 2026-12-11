import { useEffect, useRef, useState } from 'react';
import { useModal } from '../../hooks/useModal.js';
import { toApiDateTime, toLocalDateTimeValue } from '../../utils/format.js';

const categories = ['Technology', 'Music', 'Business', 'Art', 'Sports'];

function initialForm(event) {
  return {
    title: event?.title || '',
    description: event?.description || '',
    venue: event?.venue || '',
    category: event?.category || 'Technology',
    starts_at: event ? toLocalDateTimeValue(event.starts_at) : '',
    ticket_price: event?.ticket_price ?? '',
    total_seats: event?.total_seats ?? '',
  };
}

export function EventForm({ event, busy, error, onClose, onSave }) {
  const [form, setForm] = useState(() => initialForm(event));
  const titleRef = useRef(null);
  useModal({ onClose, disabled: busy });

  useEffect(() => { titleRef.current?.focus(); }, []);

  function change(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function submit(e) {
    e.preventDefault();
    const values = {
      ...form,
      ticket_price: Number(form.ticket_price).toFixed(2),
      total_seats: Number(form.total_seats),
    };
    if (!event || form.starts_at !== initialForm(event).starts_at) {
      values.starts_at = toApiDateTime(form.starts_at);
    } else {
      delete values.starts_at;
    }
    onSave(values);
  }

  return (
    <div className="dialog-backdrop" role="presentation" onMouseDown={(e) => {
      if (e.target === e.currentTarget && !busy) onClose();
    }}>
      <section className="dialog event-dialog" role="dialog" aria-modal="true" aria-labelledby="event-form-title">
        <div className="dialog-header"><div><p className="eyebrow">Catalog management</p><h2 id="event-form-title">{event ? 'Edit Event' : 'Create Event'}</h2></div><button className="icon-button" type="button" aria-label="Close form" onClick={onClose} disabled={busy}><span className="material-symbols-outlined" aria-hidden="true">close</span></button></div>
        {error && <p className="form-error" role="alert">{error}</p>}
        <form className="form-stack event-form" onSubmit={submit}>
          <div className="form-grid two-col">
            <label className="field field-wide"><span>Event name</span><input ref={titleRef} required maxLength={200} value={form.title} onChange={(e) => change('title', e.target.value)} placeholder="e.g. Distributed Systems Forum" /></label>
            <label className="field"><span>Category</span><select value={form.category} onChange={(e) => change('category', e.target.value)}>{event && !categories.includes(event.category) && <option>{event.category}</option>}{categories.map((category) => <option key={category}>{category}</option>)}</select></label>
          </div>
          <label className="field"><span>Description <small>Optional</small></span><textarea rows="3" value={form.description} onChange={(e) => change('description', e.target.value)} placeholder="What should guests know about this event?" /></label>
          <label className="field"><span>Venue</span><input required maxLength={255} value={form.venue} onChange={(e) => change('venue', e.target.value)} placeholder="Venue and city" /></label>
          <div className="form-grid two-col">
            <label className="field"><span>Date &amp; time</span><input required type="datetime-local" min={event ? undefined : toLocalDateTimeValue(new Date().toISOString())} value={form.starts_at} onChange={(e) => change('starts_at', e.target.value)} /></label>
            <label className="field"><span>Ticket price (USD)</span><input required type="number" min="0" max="99999999.99" step="0.01" value={form.ticket_price} onChange={(e) => change('ticket_price', e.target.value)} placeholder="120.00" /></label>
            <label className="field"><span>Total seats</span><input required type="number" min="1" step="1" value={form.total_seats} onChange={(e) => change('total_seats', e.target.value)} placeholder="100" /></label>
          </div>
          <div className="dialog-actions event-form-actions">
            <button className="button button-outline" type="button" onClick={onClose} disabled={busy}>Cancel</button>
            <button className="button button-primary" type="submit" disabled={busy}>{busy ? 'Saving…' : 'Save Event'}</button>
          </div>
        </form>
      </section>
    </div>
  );
}
