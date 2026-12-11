import { Link, NavLink, Outlet } from 'react-router-dom';
import { useAuth } from '../../features/auth/authContext.js';

function BrandMark() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <rect x="2" y="2" width="20" height="20" rx="5" fill="#18181B" />
      <path d="M7 8.5H17M7 12H14M7 15.5H11" stroke="#FBFBF9" strokeWidth="2" strokeLinecap="round" />
      <circle cx="16.5" cy="15.5" r="2" fill="#D94E34" />
    </svg>
  );
}

export function SiteLayout() {
  const { user, signOut } = useAuth();
  const admin = user?.role === 'admin';
  const basePath = admin ? '/admin/events' : '/events';

  return (
    <div className="app-frame">
      <header className="site-header">
        <div className="header-inner">
          <div className="header-start">
            <Link to={basePath} className="brand"><BrandMark /><span>EventFlow</span></Link>
            <nav className="primary-nav" aria-label="Primary navigation">
              <NavLink to={basePath} end className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>
                {admin ? 'Event Operations' : 'Explore'}
              </NavLink>
              {!admin && <NavLink to="/bookings" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>My Bookings</NavLink>}
            </nav>
          </div>
          <details className="profile-menu">
            <summary aria-label="Open account menu">
              <span className="avatar" aria-hidden="true">{user?.name?.slice(0, 1).toUpperCase()}</span>
              <span className="profile-name">{user?.name}</span>
              <span className="material-symbols-outlined" aria-hidden="true">expand_more</span>
            </summary>
            <div className="profile-popover">
              <div className="profile-meta"><strong>{user?.name}</strong><span>{user?.email}</span></div>
              {!admin && <Link to="/bookings">My Bookings</Link>}
              {admin && <Link to="/admin/events">Admin Operations</Link>}
              <button type="button" onClick={signOut}>Sign out</button>
            </div>
          </details>
        </div>
      </header>
      <Outlet />
      <footer className="site-footer"><span>EventFlow</span><span>Thoughtfully chosen. Simply booked.</span></footer>
    </div>
  );
}
