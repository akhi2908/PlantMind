"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { AuthProvider, useAuthState } from "@/lib/auth";
import { fmtDuration, fmtTime } from "@/lib/format";
import { SessionProvider, useDisplayTime, useSession } from "@/lib/session";
import { ChatProvider, useChat } from "./Chat";

const EXPLORE = [
  ["/plant", "Plant"],
  ["/alerts", "Alerts"],
  ["/cases", "Cases"],
  ["/work-orders", "Work orders"],
  ["/approvals", "Approvals"],
  ["/graph", "Graph"],
] as const;

const STALE_S = 5 * 60;

function onPath(path: string, href: string): boolean {
  return path === href || path.startsWith(`${href}/`);
}

function LiveChip() {
  const { clock } = useSession();
  const shown = useDisplayTime();
  if (!clock || !shown) return <span className="live-chip">Connecting…</span>;
  const lag = (Date.now() - Date.parse(clock.live_time)) / 1000;
  const stale = lag > STALE_S;
  const title = `${fmtTime(shown, true)}${stale ? ` · data ${fmtDuration(lag)} behind real time` : ""}`;
  return (
    <span className="live-chip" role="status" title={title} aria-label={`Live plant time ${fmtTime(shown, true)}`}>
      <span className="live-dot" aria-hidden />
      <span className="live-time">{shown.toISOString().slice(11, 19)}</span>
      {stale && <span className="live-stale">behind</span>}
    </span>
  );
}

function Frame({ children }: { children: ReactNode }) {
  const auth = useAuthState();
  const { me, error } = useSession();
  const { open, setOpen } = useChat();
  const path = usePathname();
  return (
    <div className={`app${open ? " with-chat" : ""}`}>
      <header className="topbar">
        <div className="shell-left">
          <Link href="/" className="brand">PlantMind</Link>
          <details className="nav-explore" key={path}>
            <summary>Explore</summary>
            <div className="nav-explore-menu">
              {EXPLORE.map(([href, label]) => (
                <Link key={href} href={href}>{label}</Link>
              ))}
              <Link href="/documents">Documents</Link>
            </div>
          </details>
        </div>
        <span className="grow" />
        <div className="shell-right">
          <button type="button" className={open ? "shell-chat on" : "shell-chat"} onClick={() => setOpen(!open)}>Chat</button>
          <LiveChip />
          {me && <span className="role-badge">{me.role}</span>}
          <auth.UserMenu />
        </div>
      </header>
      <div className="explore-wrap">
        <nav className="explore" aria-label="Explore">
          <span className="explore-label">Explore</span>
          <div className="explore-links">
            {EXPLORE.map(([href, label], i) => (
              <span key={href} className="explore-item">
                {i > 0 && <span className="explore-sep">·</span>}
                <Link href={href} className={onPath(path, href) ? "on" : ""}>{label}</Link>
              </span>
            ))}
          </div>
        </nav>
      </div>
      {error && <div className="error banner">Could not start your session: {error}</div>}
      <main>{children}</main>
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
