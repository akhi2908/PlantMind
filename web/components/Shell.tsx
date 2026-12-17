"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { AuthProvider, useAuthState } from "@/lib/auth";
import { SessionProvider, useSession } from "@/lib/session";
import { ClockBar } from "./ClockBar";
import { ChatProvider, useChat } from "./Chat";

const NAV = [
  ["/", "Plant"],
  ["/alerts", "Alerts"],
  ["/cases", "Cases"],
  ["/documents", "Documents"],
  ["/graph", "Graph"],
  ["/work-orders", "Work orders"],
  ["/approvals", "Approvals"],
] as const;

function Frame({ children }: { children: ReactNode }) {
  const auth = useAuthState();
  const { me, error } = useSession();
  const { open, setOpen } = useChat();
  const path = usePathname();
  return (
    <div className={`app${open ? " with-chat" : ""}`}>
      <header className="topbar">
        <Link href="/" className="brand">PlantMind</Link>
        <nav>
          {NAV.map(([href, label]) => (
            <Link key={href} href={href}
                  className={(href === "/" ? path === "/" : path.startsWith(href)) ? "active" : ""}>
              {label}
            </Link>
          ))}
        </nav>
        <span className="grow" />
        <button className={open ? "primary" : ""} onClick={() => setOpen(!open)}>Chat</button>
        {me && <span className={`badge role-${me.role}`}>{me.role}</span>}
        <auth.UserMenu />
      </header>
      <ClockBar />
      {error && <div className="error banner">Could not start your session: {error}</div>}
      <main>
        {children}
      </main>
    </div>
  );
}

function Gate({ children }: { children: ReactNode }) {
  const auth = useAuthState();
  if (!auth.ready) return <div className="center muted">Loading…</div>;
  if (!auth.signedIn)
    return (
      <div className="center">
        <div className="welcome">
          <h1>PlantMind</h1>
          <p className="muted">Plant operations: live process data, alerts, cases and AI agents.</p>
          <auth.SignInView />
        </div>
      </div>
    );
  return (
    <SessionProvider>
      <ChatProvider>
        <Frame>{children}</Frame>
      </ChatProvider>
    </SessionProvider>
  );
}

export function Shell({ children }: { children: ReactNode }) {
  return (
    <AuthProvider>
      <Gate>{children}</Gate>
    </AuthProvider>
  );
}
