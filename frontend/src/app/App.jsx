import { lazy, Suspense } from 'react';
import { Link, Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom';
import { useAuth } from '../features/auth/authContext.js';
import { SiteLayout } from '../components/layout/SiteLayout.jsx';
import { LoadingPage } from '../components/ui/Feedback.jsx';

const SignInPage = lazy(() => import('../features/auth/SignInPage.jsx'));
const LandingPage = lazy(() => import('../features/landing/LandingPage.jsx'));
const ExploreEventsPage = lazy(() => import('../features/events/ExploreEventsPage.jsx'));
const EventDetailsPage = lazy(() => import('../features/events/EventDetailsPage.jsx'));
const MyBookingsPage = lazy(() => import('../features/bookings/MyBookingsPage.jsx'));
const AdminEventsPage = lazy(() => import('../features/admin/AdminEventsPage.jsx'));

function ProtectedRoute({ roles }) {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) return <LoadingPage label="Checking your session" />;
  if (!user) return <Navigate to="/sign-in" replace state={{ from: location }} />;
  if (roles && !roles.includes(user.role)) {
    return <Navigate to={user.role === 'admin' ? '/admin/events' : '/events'} replace />;
  }
  return <Outlet />;
}

function HomeRedirect() {
  const { user, loading } = useAuth();
  if (loading) return <LoadingPage label="Preparing EventFlow" />;
  if (user) return <Navigate to={user.role === 'admin' ? '/admin/events' : '/events'} replace />;
  return <LandingPage />;
}

function NotFoundPage() {
  return (
    <main className="page-wrap py-20 text-center">
      <p className="eyebrow">404 · Page not found</p>
      <h1 className="display-title mt-3">This page isn’t on the program.</h1>
      <Link className="button button-primary mt-8" to="/events">Back to events</Link>
    </main>
  );
}

export function App() {
  return (
    <Suspense fallback={<LoadingPage label="Loading EventFlow" />}>
      <Routes>
        <Route path="/" element={<HomeRedirect />} />
        <Route path="/sign-in" element={<SignInPage />} />
        <Route element={<ProtectedRoute roles={['customer']} />}>
          <Route element={<SiteLayout />}>
            <Route path="/events" element={<ExploreEventsPage />} />
          </Route>
        </Route>
        <Route element={<ProtectedRoute roles={['customer']} />}>
          <Route element={<SiteLayout />}>
            <Route path="/events/:eventId" element={<EventDetailsPage />} />
            <Route path="/bookings" element={<MyBookingsPage />} />
          </Route>
        </Route>
        <Route element={<ProtectedRoute roles={['admin']} />}>
          <Route element={<SiteLayout />}>
            <Route path="/admin/events" element={<AdminEventsPage />} />
          </Route>
        </Route>
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Suspense>
  );
}
