"use client";
// Login. With a Clerk publishable key the app uses Clerk; without one it runs in dev mode (pick a name and a
// role), which the API accepts only when it runs with PLANTMIND_AUTH=dev.
import { SignIn, UserButton, useAuth, useUser } from "@clerk/nextjs";
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

export const CLERK_KEY = process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY ?? "";

export type Auth = {
  ready: boolean;
  signedIn: boolean;
  userKey: string; // stable per user, for remembering the session
  displayName: string;
  getToken: () => Promise<string | null>;
  signOut: () => void;
  SignInView: () => ReactNode;
  UserMenu: () => ReactNode;
};

const AuthContext = createContext<Auth | null>(null);

export function useAuthState(): Auth {
  const a = useContext(AuthContext);
  if (!a) throw new Error("AuthProvider missing");
  return a;
}

function ClerkBridge({ children }: { children: ReactNode }) {
  const { isLoaded, isSignedIn, getToken, signOut, userId } = useAuth();
  const { user } = useUser();
  const value = useMemo<Auth>(
    () => ({
      ready: isLoaded,
      signedIn: !!isSignedIn,
      userKey: userId ?? "",
      displayName: user?.fullName || user?.primaryEmailAddress?.emailAddress || "",
      getToken: () => getToken(),
      signOut: () => void signOut(),
      SignInView: () => <SignIn routing="hash" />,
      UserMenu: () => <UserButton />,
    }),
    [isLoaded, isSignedIn, getToken, signOut, userId, user],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

const DEV_KEY = "plantmind.devUser";
type DevUser = { name: string; role: "visitor" | "approver" };

function DevSignIn({ onSignIn }: { onSignIn: (u: DevUser) => void }) {
  const [name, setName] = useState("");
  const [role, setRole] = useState<DevUser["role"]>("visitor");
  const clean = name.trim().toLowerCase().replace(/[^a-z0-9_-]/g, "");
  return (
    <form
      className="card signin"
      onSubmit={(e) => {
        e.preventDefault();
        if (clean) onSignIn({ name: clean, role });
      }}
    >
      <h2>Sign in (development)</h2>
      <p className="muted">
        Clerk is not configured yet, so this local sign-in stands in for it. The API must run with
        <code> PLANTMIND_AUTH=dev</code>.
      </p>
      <label>
        Name
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. alex" autoFocus />
      </label>
      <label>
        Role
        <select value={role} onChange={(e) => setRole(e.target.value as DevUser["role"])}>
          <option value="visitor">visitor</option>
          <option value="approver">approver</option>
        </select>
      </label>
      <button className="primary" disabled={!clean}>
        Sign in
      </button>
    </form>
  );
}

function DevAuth({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<DevUser | null>(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const raw = localStorage.getItem(DEV_KEY);
    if (raw) setUser(JSON.parse(raw));
    setReady(true);
  }, []);
  const signIn = useCallback((u: DevUser) => {
    localStorage.setItem(DEV_KEY, JSON.stringify(u));
    setUser(u);
  }, []);
  const signOut = useCallback(() => {
    localStorage.removeItem(DEV_KEY);
    setUser(null);
  }, []);
  const value = useMemo<Auth>(
    () => ({
      ready,
      signedIn: !!user,
      userKey: user ? `dev_${user.name}` : "",
      displayName: user ? `${user.name} (${user.role})` : "",
      getToken: async () => (user ? `dev:${user.name}:${user.role}` : null),
      signOut,
      SignInView: () => <DevSignIn onSignIn={signIn} />,
      UserMenu: () => (
        <button className="ghost" onClick={signOut} title="Sign out">
          {user?.name} · sign out
        </button>
      ),
    }),
    [ready, user, signIn, signOut],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// With Clerk, the root layout wraps the app in <ClerkProvider>.
export function AuthProvider({ children }: { children: ReactNode }) {
  return CLERK_KEY ? <ClerkBridge>{children}</ClerkBridge> : <DevAuth>{children}</DevAuth>;
}
