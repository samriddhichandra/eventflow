import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { EventCard } from '../../components/ui/EventCard.jsx';
import { EmptyState, ErrorNotice } from '../../components/ui/Feedback.jsx';
import { EventGridSkeleton } from '../../components/ui/Skeleton.jsx';
import { eventService } from './eventService.js';

const categories = ['All Events', 'Technology', 'Music', 'Business', 'Art', 'Sports'];
const PAGE_SIZE = 12;

function apiDate(value, endOfDay = false) {
  if (!value) return undefined;
  return new Date(`${value}T${endOfDay ? '23:59:59' : '00:00:00'}`).toISOString();
}

export default function ExploreEventsPage() {
  const [search, setSearch] = useState('');
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('All Events');
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [priceRange, setPriceRange] = useState('all');
  const [events, setEvents] = useState([]);
  const [skip, setSkip] = useState(0);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const timer = window.setTimeout(() => setQuery(search.trim()), 250);
    return () => window.clearTimeout(timer);
  }, [search]);

  const loadEvents = useCallback(async ({ append = false, nextSkip = 0 } = {}) => {
    if (append) setLoadingMore(true);
    else setLoading(true);
    setError('');
    try {
      const result = await eventService.list({
        q: query,
        category: category === 'All Events' ? '' : category,
        start_from: apiDate(from),
        start_to: apiDate(to, true),
        skip: nextSkip,
        limit: PAGE_SIZE,
      });
      setEvents((current) => append ? [...current, ...result] : result);
      setSkip(nextSkip + result.length);
      setHasMore(result.length === PAGE_SIZE);
    } catch (requestError) {
      setError(requestError.message);
      if (!append) setEvents([]);
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  }, [query, category, from, to]);

  useEffect(() => {
    const timer = window.setTimeout(() => { loadEvents({ nextSkip: 0 }); }, 0);
    return () => window.clearTimeout(timer);
  }, [loadEvents]);

  const visibleEvents = useMemo(() => events.filter((event) => {
    const price = Number(event.ticket_price);
    if (priceRange === 'under100') return price < 100;
    if (priceRange === '100to200') return price >= 100 && price <= 200;
    if (priceRange === 'over200') return price > 200;
    return true;
  }), [events, priceRange]);

  function resetFilters() {
    setSearch('');
    setQuery('');
    setCategory('All Events');
    setFrom('');
    setTo('');
    setPriceRange('all');
  }

  return (
    <main className="page-wrap page-content">
      <section className="page-heading explore-heading">
        <div>
          <p className="eyebrow">A calendar worth keeping</p>
          <h1 className="display-title">Find your next experience.</h1>
          <p className="page-subtitle">Curated conferences, live performances, and hands-on studio workshops.</p>
        </div>
      </section>

      <section className="discovery-panel" aria-label="Search and filter events">
        <label className="search-field">
          <span className="material-symbols-outlined" aria-hidden="true">search</span>
          <input type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search by event, venue, or category" aria-label="Search events" />
        </label>
        <label className="filter-field"><span className="filter-label">From</span><input type="date" value={from} onChange={(event) => setFrom(event.target.value)} aria-label="Starting date" /></label>
        <label className="filter-field"><span className="filter-label">To</span><input type="date" value={to} onChange={(event) => setTo(event.target.value)} aria-label="Ending date" min={from || undefined} /></label>
        <label className="filter-field price-filter"><span className="filter-label">Price</span>
          <select value={priceRange} onChange={(event) => setPriceRange(event.target.value)} aria-label="Filter by price">
            <option value="all">Any price</option><option value="under100">Under $100</option><option value="100to200">$100–$200</option><option value="over200">$200+</option>
          </select>
        </label>
      </section>

      <div className="category-row">
        <div className="category-list" role="group" aria-label="Event categories">
          {categories.map((item) => (
            <button key={item} type="button" className={category === item ? 'category-filter selected' : 'category-filter'} aria-pressed={category === item} onClick={() => setCategory(item)}>{item}</button>
          ))}
        </div>
        {!loading && <span className="result-count">{visibleEvents.length}{hasMore ? '+' : ''} events available</span>}
      </div>

      <ErrorNotice message={error} onRetry={() => loadEvents({ nextSkip: 0 })} />
      {loading ? <EventGridSkeleton label="Finding upcoming events" /> : visibleEvents.length === 0 ? (
        <EmptyState title="No matching events found" action={<button className="button button-primary" type="button" onClick={resetFilters}>Reset Filters</button>}>
          Try clearing your search or broadening the date and price filters.
        </EmptyState>
      ) : (
        <>
          <section className="event-grid" aria-label="Upcoming events">
            {visibleEvents.map((event) => <EventCard key={event.id} event={event} />)}
          </section>
          {hasMore && (
            <div className="load-more-row">
              <button className="button button-outline" type="button" disabled={loadingMore} onClick={() => loadEvents({ append: true, nextSkip: skip })}>
                {loadingMore ? 'Loading…' : 'Load More Events'}
              </button>
            </div>
          )}
        </>
      )}
      <div className="discovery-footnote"><span className="material-symbols-outlined" aria-hidden="true">verified</span><span>Every event is listed with live availability from EventFlow.</span><Link to="/bookings">View your bookings</Link></div>
    </main>
  );
}
