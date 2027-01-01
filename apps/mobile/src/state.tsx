import React, {createContext, useContext, useEffect, useMemo, useRef, useState} from 'react';
import {AppState} from 'react-native';
import {focusManager, QueryClient, useQuery} from '@tanstack/react-query';
import * as SecureStore from 'expo-secure-store';
import {randomUUID} from 'expo-crypto';
import {clearLastNotificationResponseAsync} from 'expo-notifications';
import {type Account, type Api, ApiError, baseUrl, client, explain, type Plant, type Session, type Source} from './api';

const credentialKey = 'plantiq.session.v1';
const installKey = 'plantiq.installation.v1';
export const queryClient = new QueryClient({defaultOptions: {queries: {
  gcTime: 5 * 60_000, staleTime: 5000, retry: (count, error) => error instanceof ApiError && error.status === 0 && count < 1,
}, mutations: {retry: false}}});

type Auth = {
  api: Api | null; account: Account | null; generation: number; restoring: boolean; error: string; busy: boolean;
  login: (username: string, password: string) => Promise<void>; logout: () => Promise<void>; retryRestore?: () => void;
};
const SessionContext = createContext<Auth | null>(null);

let installPromise: Promise<string> | undefined;
export function installationId(): Promise<string> {
  if (!installPromise) {
    installPromise = SecureStore.getItemAsync(installKey).then(async current => {
      if (current) return current;
      const id = randomUUID();
      await SecureStore.setItemAsync(installKey, id);
      return id;
    }).catch(error => {installPromise = undefined; throw error;});
  }
  return installPromise;
}

export function useAuth() {
  const context = useContext(SessionContext);
  if (!context) throw new Error('Session provider missing');
  return context;
}

export function SessionProvider({children}: {children: React.ReactNode}) {
  const [session, setSession] = useState<Session | null>(null);
  const [account, setAccount] = useState<Account | null>(null);
  const [restoring, setRestoring] = useState(true);
  const [error, setError] = useState('');
  const [generation, setGeneration] = useState(0);
  const [busy, setBusy] = useState(false);
  const [restoreFailed, setRestoreFailed] = useState(false);
  const [restoreAttempt, setRestoreAttempt] = useState(0);
  const epoch = useRef(0);
  const signInFlight = useRef(false);
  const {origin, errorText} = useMemo(() => {
    try { return {origin: baseUrl(process.env.EXPO_PUBLIC_API_BASE_URL, __DEV__), errorText: ''}; }
    catch { return {origin: '', errorText: 'Alamat backend belum dikonfigurasi. Periksa EXPO_PUBLIC_API_BASE_URL.'}; }
  }, []);
  function clear() {
    epoch.current++;
    void queryClient.cancelQueries();
    queryClient.clear();
    setSession(null);
    setAccount(null);
    setGeneration(value => value + 1);
    return SecureStore.deleteItemAsync(credentialKey);
  }

  useEffect(() => {
    const controller = new AbortController();
    const active = AppState.addEventListener('change', state => focusManager.setFocused(state === 'active'));
    focusManager.setFocused(AppState.currentState === 'active' || AppState.currentState === null);
    async function restore() {
      if (!origin) return;
      let saved: (Session & {origin: string}) | null = null;
      try {
        const raw = await SecureStore.getItemAsync(credentialKey);
        saved = raw ? JSON.parse(raw) : null;
        if (!saved || saved.origin !== origin || !saved.access_token || !(Date.parse(saved.expires_at) > Date.now())) {
          if (raw) await SecureStore.deleteItemAsync(credentialKey);
          return;
        }
        const user = await client(origin, saved.access_token)<Account>('/auth/me', {signal: controller.signal});
        if (controller.signal.aborted) return;
        setAccount(user);
        setSession(saved);
      } catch (cause) {
        if (controller.signal.aborted) return;
        if (cause instanceof ApiError && cause.status === 401) await SecureStore.deleteItemAsync(credentialKey).catch(() => {});
        if (saved && cause instanceof ApiError && cause.status !== 401) setRestoreFailed(true);
        setError(saved ? explain(cause) : 'Penyimpanan sesi tidak dapat dibaca. Silakan masuk.');
      } finally {
        if (!controller.signal.aborted) setRestoring(false);
      }
    }
    if (origin) void restore();
    else setRestoring(false);
    return () => {controller.abort(); active.remove();};
  }, [origin, restoreAttempt]);

  const activeApi = useMemo(() => {
    const currentEpoch = epoch.current;
    return session ? client(origin, session.access_token, () => {
      if (epoch.current !== currentEpoch) return;
      void clear().catch(() => {});
      setError('Sesi telah berakhir. Masuk kembali.');
    }) : null;
  }, [session, origin]);

  useEffect(() => {
    if (!session) return;
    const currentEpoch = epoch.current;
    const expiry = setTimeout(() => {
      if (epoch.current === currentEpoch) {
        void clear().catch(() => {});
        setError('Sesi telah berakhir. Masuk kembali.');
      }
    }, Math.max(0, Date.parse(session.expires_at) - Date.now()));
    return () => clearTimeout(expiry);
  }, [session]);

  async function login(username: string, password: string) {
    if (signInFlight.current || !origin) return;
    if (!username.trim() || !password) {setError('Isi nama pengguna dan kata sandi.'); return;}
    signInFlight.current = true;
    setBusy(true);
    setRestoreFailed(false);
    setError('');
    try {
      const credentials = await client(origin)<Session>('/auth/login', {method: 'POST', body: {username: username.trim(), password}});
      const user = await client(origin, credentials.access_token)<Account>('/auth/me');
      await SecureStore.setItemAsync(credentialKey, JSON.stringify({...credentials, origin}));
      queryClient.clear();
      epoch.current++;
      setGeneration(v => v + 1);
      setSession(credentials);
      setAccount(user);
    } catch (cause) {
      setError(explain(cause));
    } finally {
      signInFlight.current = false;
      setBusy(false);
    }
  }

  async function logout() {
    if (!activeApi || signInFlight.current) return;
    signInFlight.current = true;
    setBusy(true);
    try {
      const id = await SecureStore.getItemAsync(installKey);
      if (id) await activeApi('/mobile/installations/' + id, {method: 'DELETE'}).catch(() => {});
      await activeApi('/auth/logout', {method: 'POST'});
      setError('');
    } catch {
      setError('Sesi lokal ditutup. Backend belum mengonfirmasi pencabutan.');
    } finally {
      await clearLastNotificationResponseAsync().catch(() => {});
      try { await clear(); }
      catch { setError('Kredensial tidak dapat dihapus dari penyimpanan. Periksa pengaturan aplikasi.'); }
      signInFlight.current = false;
      setBusy(false);
    }
  }

  return <SessionContext.Provider value={{api: activeApi, account, generation, restoring, busy,
    error: errorText || error, login, logout, retryRestore: restoreFailed && !busy ? () => {
      setRestoreFailed(false); setRestoring(true); setError(''); setRestoreAttempt(attempt => attempt + 1);
    } : undefined}}>{children}</SessionContext.Provider>;
}

type Scope = {source: Source | null; plant: Plant | undefined; plants: Plant[]; select: (id: number) => void;
  pending: boolean; error: unknown; refresh: () => void; interval: number};
const ScopeContext = createContext<Scope | null>(null);
export function useScope() {
  const context = useContext(ScopeContext);
  if (!context) throw new Error('Plant scope missing');
  return context;
}
export function ScopeProvider({children}: {children: React.ReactNode}) {
  const {api, generation} = useAuth();
  const [choice, setChoice] = useState<number>();
  const context = useQuery({queryKey: ['context', generation], queryFn: ({signal}) =>
    api!<{source: Source; poll_interval_seconds: number}>('/monitoring/context', {signal})});
  const plants = useQuery({queryKey: ['plants', generation], queryFn: ({signal}) => api!<Plant[]>('/plants', {signal})});
  const active = plants.data?.filter(p => p.is_active) ?? [];
  const selected = active.find(p => p.id === choice) ?? active[0];
  return <ScopeContext.Provider value={{
    source: context.data?.source ?? null, plant: selected, plants: active, select: setChoice,
    pending: plants.isPending || context.isPending, error: plants.error ?? context.error,
    refresh: () => {void plants.refetch(); void context.refetch();},
    interval: Math.max(5000, (context.data?.poll_interval_seconds ?? 10) * 1000),
  }}>{children}</ScopeContext.Provider>;
}
