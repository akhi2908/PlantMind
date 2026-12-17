"use client";
// The visitor's session: its id, its clock, and an authenticated fetch. Every read goes through
// /api/sessions/<id>/..., which the API caps at this session's clock. The UI only uses live sessions; a session
// found in replay (the API still offers it, for tests) is switched back to live.
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { useAuthState } from "./auth";

export type ClockState = {
  session_id: string;
  mode: "live" | "replay";
  now: string;
  live_time: string;
  behind_live_s: number;
  sim_start: string;
  sim_end: string;
  speed: number;
  playing: boolean;
  jumped?: boolean;
};

export type Me = { user_id: string; role: "visitor" | "approver"; is_approver: boolean };

type Session = {
  sid: string | null;
  me: Me | null;
  clock: ClockState | null;
  error: string | null;
  version: number; // bumps whenever the clock moves enough that views should reload
  api: <T = unknown>(path: string, init?: RequestInit) => Promise<T>;
  refresh: () => void;
};

const SessionContext = createContext<Session | null>(null);

export function useSession(): Session {
  const s = useContext(SessionContext);
  if (!s) throw new Error("SessionProvider missing");
  return s;
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

const POLL_MS = 3000;
const RELOAD_PLANT_MS = 5 * 60 * 1000; // reload views when the clock has moved this much plant time

export function SessionProvider({ children }: { children: ReactNode }) {
  const auth = useAuthState();
  const [sid, setSid] = useState<string | null>(null);
  const [me, setMe] = useState<Me | null>(null);
  const [clock, setClock] = useState<ClockState | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);
  const lastLoaded = useRef<number>(0);

  const raw = useCallback(
    async <T,>(path: string, init?: RequestInit): Promise<T> => {
      const token = await auth.getToken();
      const res = await fetch(path, {
        ...init,
        headers: {
          ...(init?.body ? { "Content-Type": "application/json" } : {}),
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
          ...init?.headers,
        },
      });
      if (!res.ok) {
        let msg = res.statusText;
        try {
          const j = await res.json();
          msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail ?? j);
        } catch {}
        throw new ApiError(res.status, msg);
      }
      return res.json() as Promise<T>;
    },
    [auth],
  );

  const toLive = useCallback(
    (id: string) =>
      raw<ClockState>(`/api/sessions/${id}/clock`, { method: "POST", body: JSON.stringify({ action: "live" }) }),
    [raw],
  );

  // Start or resume this user's session.
  useEffect(() => {
    if (!auth.signedIn) {
      setSid(null);
      setMe(null);
      setClock(null);
      return;
    }
    let cancelled = false;
    (async () => {
      try {
        const who = await raw<Me>("/api/me");
        if (cancelled) return;
        setMe(who);
        const key = `plantmind.session.${auth.userKey}`;
        const saved = localStorage.getItem(key);
        let st: ClockState | null = null;
        if (saved) {
          try {
            st = await raw<ClockState>(`/api/sessions/${saved}/clock`);
          } catch (e) {
            if (!(e instanceof ApiError && e.status === 404)) throw e;
          }
        }
        if (!st) {
          st = await raw<ClockState>("/api/sessions", { method: "POST", body: JSON.stringify({ mode: "live" }) });
          localStorage.setItem(key, st.session_id);
        }
        if (st.mode !== "live") st = await toLive(st.session_id);
        if (cancelled) return;
        setSid(st.session_id);
        setClock(st);
        setError(null);
        lastLoaded.current = Date.parse(st.now);
        setVersion((v) => v + 1);
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [auth.signedIn, auth.userKey, raw, toLive]);

  const apply = useCallback((st: ClockState, force = false) => {
    setClock(st);
    const t = Date.parse(st.now);
    if (force || Math.abs(t - lastLoaded.current) >= RELOAD_PLANT_MS) {
      lastLoaded.current = t;
      setVersion((v) => v + 1);
    }
  }, []);

  // Poll the clock.
  useEffect(() => {
    if (!sid) return;
    const id = setInterval(async () => {
      try {
        const st = await raw<ClockState>(`/api/sessions/${sid}/clock`);
        if (st.mode !== "live") apply(await toLive(sid), true);
        else apply(st);
      } catch {}
    }, POLL_MS);
    return () => clearInterval(id);
  }, [sid, raw, apply, toLive]);

  const api = useCallback(
    <T,>(path: string, init?: RequestInit) => {
      if (!sid) return Promise.reject(new ApiError(0, "no session yet"));
      return raw<T>(`/api/sessions/${sid}${path}`, init);
    },
    [sid, raw],
  );

  const refresh = useCallback(() => setVersion((v) => v + 1), []);

  return (
    <SessionContext.Provider value={{ sid, me, clock, error, version, api, refresh }}>
      {children}
    </SessionContext.Provider>
  );
}

/** Fetch a session path; reloads when the clock moves (version) or `deps` change. */
export function useApi<T>(path: string | null, deps: unknown[] = []) {
  const { api, version, sid } = useSession();
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  useEffect(() => {
    if (!sid || !path) return;
    let cancelled = false;
    setLoading(true);
    api<T>(path)
      .then((d) => {
        if (!cancelled) {
          setData(d);
          setError(null);
        }
      })
      .catch((e) => !cancelled && setError(e.message))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sid, path, version, ...deps]);
  return { data, error, loading };
}

/** The clock as the user sees it, advanced between polls. */
export function useDisplayTime(): Date | null {
  const { clock } = useSession();
  const [, tick] = useState(0);
  const base = useRef<{ wall: number; clock: ClockState | null }>({ wall: Date.now(), clock: null });
  if (base.current.clock !== clock) base.current = { wall: Date.now(), clock };
  useEffect(() => {
    const id = setInterval(() => tick((x) => x + 1), 250);
    return () => clearInterval(id);
  }, []);
  if (!clock) return null;
  const elapsed = Date.now() - base.current.wall;
  const rate = clock.mode === "live" ? 1 : 0;
  const t = Math.min(Date.parse(clock.now) + elapsed * rate, Date.parse(clock.sim_end));
  return new Date(t);
}
