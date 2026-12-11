import { useCallback, useEffect, useMemo, useState } from 'react';
import { authService } from './authService.js';
import { tokenStorage } from '../../services/api.js';
import { AuthContext } from './authContext.js';

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(tokenStorage.get()));

  useEffect(() => {
    let active = true;
    const token = tokenStorage.get();
    if (!token) return () => { active = false; };
    authService.me()
      .then((currentUser) => { if (active) setUser(currentUser); })
      .catch(() => { tokenStorage.clear(); if (active) setUser(null); })
      .finally(() => { if (active) setLoading(false); });

    return () => { active = false; };
  }, []);

  useEffect(() => {
    const handleUnauthorized = () => setUser(null);
    window.addEventListener('eventflow:unauthorized', handleUnauthorized);
    return () => window.removeEventListener('eventflow:unauthorized', handleUnauthorized);
  }, []);

  const signIn = useCallback(async (email, password) => {
    const result = await authService.login({ email, password });
    tokenStorage.set(result.access_token);
    try {
      const currentUser = await authService.me();
      setUser(currentUser);
      return currentUser;
    } catch (error) {
      tokenStorage.clear();
      setUser(null);
      throw error;
    }
  }, []);

  const register = useCallback(async (values) => {
    await authService.register(values);
    return signIn(values.email, values.password);
  }, [signIn]);

  const signOut = useCallback(() => {
    tokenStorage.clear();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, loading, signIn, register, signOut }),
    [user, loading, signIn, register, signOut],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
