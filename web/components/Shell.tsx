"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Suspense, useEffect, useState, type ReactNode } from "react";
import { AuthProvider, useAuthState } from "@/lib/auth";
import { fmtDuration, fmtTime } from "@/lib/format";
import { HierarchyPinProvider, useHierarchyPin } from "@/lib/hierarchyPin";
import { SessionProvider, useDisplayTime, useSession } from "@/lib/session";
import { ChatProvider, useChat } from "./Chat";
import { HierarchyRail } from "./HierarchyRail";

const EXPLORE = [
  ["/plant", "Plant"],
  ["/graphs", "Explorer"],
  ["/alerts", "Alerts"],
  ["/cases", "Cases"],
  ["/analytics", "Analytics"],
  ["/work-orders", "Work orders"],
  ["/approvals", "Approvals"],
  ["/agents", "Agents"],
  ["/graph", "Graph"],
  ["/documents", "Documents"],
] as const;

const STALE_S = 5 * 60;
const RAIL_MQ = "(max-width: 1100px)";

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

function ScopeChip() {
  const { pin, unpin } = useHierarchyPin();
  if (!pin) return null;
  return (
    <span className="pin-chip" role="status" title={`Filtering every list to ${pin.label} and its children`}>
      <span className="pin-chip-label">Scoped · {pin.label}</span>
      <button type="button" className="pin-chip-clear" onClick={unpin} aria-label={`Clear scope ${pin.label}`}>
        Clear
      </button>
    </span>
  );
}

function Frame({ children }: { children: ReactNode }) {
  const auth = useAuthState();
  const { me, error } = useSession();
  const { open, setOpen } = useChat();
  const path = usePathname();
  const showRail = path !== "/";
  const [railOpen, setRailOpen] = useState(true);
  const [narrow, setNarrow] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined" || !window.matchMedia) return;
    const mq = window.matchMedia(RAIL_MQ);
    const sync = () => {
      const n = mq.matches;
      setNarrow(n);
      setRailOpen(!n);
    };
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    if (showRail) return;
    setRailOpen(true);
  }, [showRail]);

  // Never show the shell rail on Attention home — canvas stays full-bleed.
  const railVisible = showRail && (railOpen || !narrow);

  return (
    <div
      className={`app${open ? " with-chat" : ""}${showRail ? " with-rail" : " home-route"}${railVisible ? " rail-open" : ""}`}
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
          {showRail && (
            <button
              type="button"
              className={railVisible ? "shell-rail-tog on" : "shell-rail-tog"}
              aria-expanded={railVisible}
              aria-controls="shell-hierarchy-rail"
              onClick={() => setRailOpen((v) => !v)}
            >
              Hierarchy
            </button>
          )}
          <ScopeChip />
          <button type="button" className={open ? "shell-chat on" : "shell-chat"} onClick={() => setOpen(!open)}>Chat</button>
          <LiveChip />
          {me && <span className="role-badge">{me.role}</span>}
          <auth.UserMenu />
        </div>
      </header>
      {error && <div className="error banner">Could not start your session: {error}</div>}
      <div className="shell-body">
        {showRail && railVisible && (
          <div id="shell-hierarchy-rail" className="shell-rail-slot">
            <Suspense fallback={<aside className="home-tree shell-rail" aria-hidden />}>
              <HierarchyRail />
            </Suspense>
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
