"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Suspense, useEffect, useState, type ReactNode } from "react";
import { AuthProvider, useAuthState } from "@/lib/auth";
import { fmtDuration, fmtTime } from "@/lib/format";
import { HierarchyPinProvider } from "@/lib/hierarchyPin";
import { SessionProvider, useDisplayTime, useSession } from "@/lib/session";
import { ChatProvider, useChat } from "./Chat";
import { HierarchyRail, RailPinButton } from "./HierarchyRail";

const EXPLORE = [
  ["/graphs", "Explorer"],
  ["/alerts", "Alerts"],
  ["/cases", "Cases"],
  ["/analytics", "Analytics"],
  ["/work-orders", "Work orders"],
  ["/approvals", "Approvals"],
  ["/agents", "Agents"],
  ["/usage", "Usage"],
  ["/graph", "Graph"],
  ["/documents", "Documents"],
] as const;

const STALE_S = 5 * 60;
const RAIL_DOCK_KEY = "plantmind.railDocked";

function onPath(path: string, href: string): boolean {
  return path === href || path.startsWith(`${href}/`);
}

function zoneClock(d: Date): { time: string; zone: string } {
  const parts = new Intl.DateTimeFormat("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hourCycle: "h23",
    timeZoneName: "short",
  }).formatToParts(d);
  const get = (type: string) => parts.find((p) => p.type === type)?.value ?? "";
  return { time: `${get("hour")}:${get("minute")}:${get("second")}`, zone: get("timeZoneName") || "local" };
}

function LiveChip() {
  const { clock } = useSession();
  const shown = useDisplayTime();
  if (!clock || !shown) return <span className="live-chip">Connecting…</span>;
  const lag = (Date.now() - Date.parse(clock.live_time)) / 1000;
  const stale = lag > STALE_S;
  const utc = shown.toISOString().slice(11, 19);
  const local = zoneClock(shown);
  const title = `${fmtTime(shown, true)} · ${local.time} ${local.zone}${stale ? ` · data ${fmtDuration(lag)} behind real time` : ""}`;
  return (
    <span className="live-chip" role="status" title={title} aria-label={`Plant time ${utc} UTC, ${local.time} ${local.zone}`}>
      <span className="live-dot" aria-hidden />
      <span className="live-clocks">
        <span className="live-clock"><span className="live-time">{utc}</span><span className="live-zone">UTC</span></span>
        <span className="live-clock"><span className="live-time">{local.time}</span><span className="live-zone">{local.zone}</span></span>
      </span>
      {stale && <span className="live-stale">behind</span>}
    </span>
  );
}

function Frame({ children }: { children: ReactNode }) {
  const auth = useAuthState();
  const { me, error } = useSession();
  const { open, setOpen } = useChat();
  const path = usePathname();
  const showRail = path !== "/";
  // Panel is open by default. Pin keeps it docked; unpin removes it from the layout and leaves the pin.
  const [docked, setDocked] = useState(true);
  const [dockReady, setDockReady] = useState(false);

  useEffect(() => {
    if (localStorage.getItem(RAIL_DOCK_KEY) === "0") setDocked(false);
    setDockReady(true);
  }, []);

  useEffect(() => {
    if (!dockReady) return;
    localStorage.setItem(RAIL_DOCK_KEY, docked ? "1" : "0");
  }, [docked, dockReady]);

  return (
    <div
      className={`app${open ? " with-chat" : ""}${showRail ? " with-rail" : " home-route"}${showRail && docked ? " rail-docked" : ""}`}
    >
      <header className="topbar">
        <Link href="/" className="brand">PlantMind</Link>
        <nav className="explore" aria-label="Explore">
          {EXPLORE.map(([href, label], i) => (
            <span key={href} className="explore-item">
              {i > 0 && <span className="explore-sep">·</span>}
              <Link href={href} className={onPath(path, href) ? "on" : ""}>{label}</Link>
            </span>
          ))}
        </nav>
        <span className="grow" />
        <div className="shell-right">
          <button type="button" className={open ? "shell-chat on" : "shell-chat"} onClick={() => setOpen(!open)}>Chat</button>
          <LiveChip />
          {me && <span className="role-badge">{me.role}</span>}
          <auth.UserMenu />
        </div>
      </header>
      {error && <div className="error banner">Could not start your session: {error}</div>}
      <div className="shell-body">
        {showRail && docked && (
          <div id="shell-hierarchy-rail" className="shell-rail-slot">
            <Suspense fallback={<aside className="home-tree shell-rail" aria-hidden />}>
              <HierarchyRail docked onToggleDock={() => setDocked(false)} />
            </Suspense>
          </div>
        )}
        {showRail && !docked && (
          <div className="shell-rail-undock">
            <RailPinButton docked={false} onToggle={() => setDocked(true)} />
          </div>
        )}
        <main>{children}</main>
      </div>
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
      <HierarchyPinProvider>
        <ChatProvider>
          <Frame>{children}</Frame>
        </ChatProvider>
      </HierarchyPinProvider>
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
