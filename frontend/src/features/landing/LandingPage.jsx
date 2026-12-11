import { Link } from 'react-router-dom';

import { lazy, Suspense } from 'react';
import './landing-gloss.css';
import { ThemeToggle } from '../../components/ui/ThemeToggle.jsx';

const EventHero3D = lazy(() => import('./EventHero3D.tsx').catch(() => ({ default: () => null })));
const canShow3D = typeof window !== 'undefined' && window.matchMedia('(min-width: 761px)').matches;
const COPYRIGHT_YEAR = new Date().getFullYear();

function BrandMark() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <rect x="2" y="2" width="20" height="20" rx="5" fill="#18181B" />
      <path d="M7 8.5H17M7 12H14M7 15.5H11" stroke="#FBFBF9" strokeWidth="2" strokeLinecap="round" />
      <circle cx="16.5" cy="15.5" r="2" fill="#D94E34" />
    </svg>
  );
}

const features = [
  { icon: 'explore', title: 'Find your kind of thing', copy: 'Browse conferences, live music, workshops, and local experiences in one considered calendar.' },
  { icon: 'confirmation_number', title: 'Know what you are booking', copy: 'See the ticket price and current seat availability before you reserve your place.' },
  { icon: 'event_available', title: 'Keep plans together', copy: 'Review your reservations and event details from one simple bookings space.' },
];

const steps = [
  { number: '01', title: 'Explore', copy: 'Search by category, date, venue, or the experience you have in mind.' },
  { number: '02', title: 'Choose', copy: 'Check event details, live availability, and ticket pricing at a glance.' },
  { number: '03', title: 'Show up', copy: 'Reserve your tickets and find your plans whenever you need them.' },
];

export default function LandingPage() {
  return (
    <div className="landing-page landing-gloss">
      <header className="site-header landing-header">
        <div className="landing-nav-inner">
          <Link to="/" className="brand"><BrandMark /><span>EventFlow</span></Link>
          <nav className="landing-nav-links" aria-label="Landing page navigation">
            <a href="#experiences">Why EventFlow</a>
            <a href="#how-it-works">How it works</a>
          </nav>
          <div className="landing-nav-actions"><ThemeToggle /><Link to="/sign-in" className="button button-primary landing-nav-cta">Sign in <span aria-hidden="true">→</span></Link></div>
        </div>
      </header>

      <main>
        <section className="landing-hero page-wrap">
          <div className="landing-hero-copy landing-reveal">
            <p className="eyebrow"><span className="landing-eyebrow-dot" /> A calendar worth keeping</p>
            <h1>Make room for<br /><span>what moves you.</span></h1>
            <p className="landing-lede">Thoughtfully chosen events. Clear details. A simpler way to make your next plan a great one.</p>
            <div className="landing-actions">
              <Link to="/sign-in" className="button button-primary landing-primary-cta">Explore experiences <span aria-hidden="true">→</span></Link>
              <a href="#how-it-works" className="button button-outline landing-secondary-cta">See how it works</a>
            </div>
            <p className="landing-reassurance"><span className="material-symbols-outlined" aria-hidden="true">verified_user</span>Live availability · Clear pricing · Easy booking history</p>
          </div>

          <div className="landing-visual landing-reveal" aria-label="Illustration of the EventFlow event discovery experience">
            <div className="landing-visual-glow" />
            {canShow3D && <div className="landing-stage-glow" aria-hidden="true" />}
            {canShow3D && <Suspense fallback={<div className="event-hero-3d" aria-hidden="true" />}><EventHero3D /></Suspense>}
            <div className="showcase-window">
              <div className="showcase-sheen" aria-hidden="true" />
              <div className="showcase-topbar">
                <div className="showcase-window-dots" aria-hidden="true"><i /><i /><i /></div>
                <span>eventflow / discover</span>
                <span className="showcase-topbar-mark"><BrandMark /></span>
              </div>
              <div className="showcase-body">
                <div className="showcase-greeting">
                  <div><span className="eyebrow">YOUR NEXT EXPERIENCE</span><h2>Find something<br />worth looking forward to.</h2></div>
                  <span className="showcase-spark material-symbols-outlined" aria-hidden="true">auto_awesome</span>
                </div>
                <div className="showcase-search"><span className="material-symbols-outlined" aria-hidden="true">search</span><span>Search events, places, and ideas</span><kbd>⌘ K</kbd></div>
                <div className="showcase-category-row" aria-hidden="true"><span className="showcase-category active">For you</span><span className="showcase-category">Music</span><span className="showcase-category">Ideas</span><span className="showcase-category">Make</span></div>
                <div className="showcase-cards" aria-hidden="true">
                  <article className="showcase-event showcase-event-main">
                    <div className="showcase-event-art"><span className="material-symbols-outlined">graphic_eq</span><i /><i /><i /><i /><i /></div>
                    <div className="showcase-event-info"><span className="showcase-event-kicker">LIVE &amp; LOCAL</span><strong>Good things happen<br />when you go out.</strong><span className="showcase-event-meta"><span><b /> Seats available</span><span>Explore the calendar <b>↗</b></span></span></div>
                  </article>
                  <article className="showcase-event showcase-event-side">
                    <div className="showcase-side-art"><span className="material-symbols-outlined">lightbulb</span><div><i /><i /><i /><i /></div></div>
                    <div className="showcase-event-info"><span className="showcase-event-kicker">NEW PERSPECTIVES</span><strong>Ideas worth<br />getting together for.</strong><span className="showcase-event-meta"><span><b /> Thoughtfully curated</span></span></div>
                  </article>
                </div>
              </div>
            </div>
            <div className="showcase-float-note"><span className="showcase-float-icon material-symbols-outlined" aria-hidden="true">event_available</span><span><strong>Your plans, together</strong><small>Bookings in one place</small></span><span className="showcase-float-check material-symbols-outlined" aria-hidden="true">check_circle</span></div>
          </div>
        </section>

        <section className="trust-strip page-wrap" aria-label="EventFlow benefits">
          <p>MADE FOR PLANS THAT FEEL LIKE YOU</p>
          <div className="trust-items">
            <span><i className="material-symbols-outlined" aria-hidden="true">bolt</i>Live seat availability</span>
            <span><i className="material-symbols-outlined" aria-hidden="true">sell</i>Clear ticket pricing</span>
            <span><i className="material-symbols-outlined" aria-hidden="true">calendar_month</i>Your plans, together</span>
          </div>
        </section>

        <section className="landing-section page-wrap" id="experiences">
          <div className="landing-section-heading landing-reveal">
            <div><p className="eyebrow">A little less searching. A lot more living.</p><h2>Good plans start<br />with a good find.</h2></div>
            <p>From a new idea to a night out, EventFlow helps you discover experiences and make the details feel easy.</p>
          </div>
          <div className="feature-grid">
            {features.map((feature, index) => (
              <article className={`feature-card landing-reveal feature-card-${index + 1}`} key={feature.title}>
                <span className="feature-icon material-symbols-outlined" aria-hidden="true">{feature.icon}</span>
                <span className="feature-index">0{index + 1}</span>
                <h3>{feature.title}</h3><p>{feature.copy}</p>
                <span className="feature-arrow material-symbols-outlined" aria-hidden="true">arrow_outward</span>
              </article>
            ))}
          </div>
        </section>

        <section className="how-section" id="how-it-works">
          <div className="page-wrap how-inner">
            <div className="landing-section-heading how-heading landing-reveal">
              <div><p className="eyebrow">Simple by design</p><h2>From “that sounds good”<br />to “I’ll see you there.”</h2></div>
              <p>No complicated planning flow. Just the information you need to find an event and make it yours.</p>
            </div>
            <div className="steps-grid">
              {steps.map((step, index) => (
                <article className="step-card landing-reveal" key={step.number}>
                  <span className="step-number">{step.number}</span>
                  <span className="step-connector" aria-hidden="true">{index < steps.length - 1 ? '················→' : ''}</span>
                  <h3>{step.title}</h3><p>{step.copy}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="landing-final-cta page-wrap landing-reveal">
          <div className="final-cta-card">
            <span className="final-cta-decoration material-symbols-outlined" aria-hidden="true">flare</span>
            <p className="eyebrow">Your next story is out there</p>
            <h2>Make a little room<br />for something memorable.</h2>
            <p>Find an event that feels like you. The rest is easy.</p>
            <Link to="/sign-in" className="button button-primary landing-primary-cta">Find your next experience <span aria-hidden="true">→</span></Link>
          </div>
        </section>
      </main>

      <footer className="landing-footer page-wrap">
        <Link to="/" className="brand"><BrandMark /><span>EventFlow</span></Link>
        <p>Thoughtfully chosen. Simply booked.</p>
        <div><a href="#experiences">Discover</a><a href="#how-it-works">How it works</a><Link to="/sign-in">Sign in</Link></div>
        <span className="landing-copyright">© {COPYRIGHT_YEAR} EventFlow</span>
      </footer>
    </div>
  );
}
