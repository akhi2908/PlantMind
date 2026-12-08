"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { AuthProvider, useAuthState } from "@/lib/auth";
import { SessionProvider, useSession } from "@/lib/session";
import { ClockBar } from "./ClockBar";
import { ChatProvider, useChat } from "./Chat";
import { Checklist } from "./Checklist";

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
  const [tour, setTourState] = useState(false);
  useEffect(() => setTourState(localStorage.getItem("plantmind.tourHidden") !== "1"), []);
  const setTour = (v: boolean) => {
    localStorage.setItem("plantmind.tourHidden", v ? "0" : "1");
    setTourState(v);
  };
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
        <button className="ghost" onClick={() => setTour(!tour)}>Tour</button>
        <button className={open ? "primary" : ""} onClick={() => setOpen(!open)}>Chat</button>
        {me && <span className={`badge role-${me.role}`}>{me.role}</span>}
        <auth.UserMenu />
      </header>
      <ClockBar />
      {error && <div className="error banner">Could not start your session: {error}</div>}
      <main>
        {tour && <Checklist onClose={() => setTour(false)} />}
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
          <p className="muted">AI agents running an industrial plant, on simulated plant data.</p>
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
