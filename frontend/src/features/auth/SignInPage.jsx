import { useMemo, useState } from 'react';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from './authContext.js';
import { ErrorNotice, LoadingPage } from '../../components/ui/Feedback.jsx';

export default function SignInPage() {
  const { user, loading, signIn, register } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mode, setMode] = useState('signin');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const strength = useMemo(() => {
    let score = 0;
    if (password.length >= 8) score += 1;
    if (/[A-Z]/.test(password) && /[a-z]/.test(password)) score += 1;
    if (/\d|[^A-Za-z0-9]/.test(password) && password.length >= 12) score += 1;
    return score;
  }, [password]);

  if (loading) return <LoadingPage label="Checking your session" />;
  if (user) return <Navigate to={user.role === 'admin' ? '/admin/events' : '/events'} replace />;

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      const currentUser = mode === 'signup'
        ? await register({ name: name.trim(), email: email.trim(), password })
        : await signIn(email.trim(), password);
      const destination = location.state?.from?.pathname;
      navigate(currentUser.role === 'admin' ? '/admin/events' : destination || '/events', { replace: true });
    } catch (requestError) {
      setError(requestError.status === 401
        ? 'Invalid email or password. Check your details, or create an account.'
        : requestError.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-brand">
        <Link to="/sign-in" className="brand brand-centered">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <rect x="2" y="2" width="20" height="20" rx="5" fill="#18181B" />
            <path d="M7 8.5H17M7 12H14M7 15.5H11" stroke="#FBFBF9" strokeWidth="2" strokeLinecap="round" />
            <circle cx="16.5" cy="15.5" r="2" fill="#D94E34" />
          </svg>
          <span>EventFlow</span>
        </Link>
        <p>Event discovery &amp; ticketing portal</p>
      </div>

      <section className="auth-card" aria-labelledby="auth-title">
        <div className="auth-tabs" role="tablist" aria-label="Authentication mode">
          <button type="button" role="tab" aria-selected={mode === 'signin'} className={mode === 'signin' ? 'auth-tab selected' : 'auth-tab'} onClick={() => { setMode('signin'); setError(''); }}>Sign In</button>
          <button type="button" role="tab" aria-selected={mode === 'signup'} className={mode === 'signup' ? 'auth-tab selected' : 'auth-tab'} onClick={() => { setMode('signup'); setError(''); }}>Create Account</button>
        </div>

        <div className="auth-heading">
          <h1 id="auth-title">{mode === 'signin' ? 'Welcome back.' : 'Join EventFlow.'}</h1>
          <p>{mode === 'signin' ? 'Sign in to manage your tickets and discover what’s next.' : 'Create an account to reserve a place at your next experience.'}</p>
        </div>

        <ErrorNotice message={error} />
        <form className="form-stack" onSubmit={submit}>
          {mode === 'signup' && (
            <label className="field">
              <span>Full name</span>
              <input autoComplete="name" value={name} onChange={(event) => setName(event.target.value)} required maxLength={150} placeholder="Your full name" />
            </label>
          )}
          <label className="field">
            <span>Email address</span>
            <input type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} required maxLength={255} placeholder="you@example.com" />
          </label>
          <label className="field">
            <span>Password</span>
            <span className="password-input-wrap">
              <input type={showPassword ? 'text' : 'password'} autoComplete={mode === 'signup' ? 'new-password' : 'current-password'} value={password} onChange={(event) => setPassword(event.target.value)} required minLength={mode === 'signup' ? 8 : 1} maxLength={128} placeholder="Enter your password" />
              <button className="icon-button password-toggle" type="button" onClick={() => setShowPassword((visible) => !visible)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
                <span className="material-symbols-outlined" aria-hidden="true">{showPassword ? 'visibility_off' : 'visibility'}</span>
              </button>
            </span>
          </label>
          {mode === 'signup' && (
            <div className="password-strength" aria-live="polite">
              <div className="strength-track" aria-hidden="true">
                {[1, 2, 3].map((segment) => <span key={segment} className={strength >= segment ? 'filled' : ''} />)}
              </div>
              <span>{password ? ['Use 8 or more characters', 'Fair password', 'Good password', 'Strong password'][strength] : 'Use at least 8 characters.'}</span>
            </div>
          )}
          <button className="button button-primary auth-submit" type="submit" disabled={busy}>
            {busy ? 'Please wait…' : mode === 'signin' ? 'Sign In to EventFlow' : 'Create Account'}
          </button>
        </form>
        <p className="auth-privacy">Your account details are stored securely. Passwords are never returned by the API.</p>
      </section>
    </main>
  );
}
