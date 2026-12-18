// Top-bar modes. Child routes stay at their current URLs; the bar highlights the parent.

export type ModeId = "now" | "explore" | "work" | "knowledge";

export type ModeLink = { href: string; label: string };

export type Mode = {
  id: ModeId;
  label: string;
  href: string;
  routes: readonly string[];
};

export const MODES: readonly Mode[] = [
  { id: "now", label: "Now", href: "/", routes: ["/", "/plant"] },
  { id: "explore", label: "Explore", href: "/graphs", routes: ["/graphs", "/explorer"] },
  { id: "work", label: "Work", href: "/alerts", routes: ["/alerts", "/cases", "/work-orders", "/approvals"] },
  { id: "knowledge", label: "Knowledge", href: "/documents", routes: ["/documents", "/graph", "/analytics"] },
];

export const WORK_LINKS: readonly ModeLink[] = [
  { href: "/alerts", label: "Alerts" },
  { href: "/cases", label: "Cases" },
  { href: "/work-orders", label: "Jobs" },
  { href: "/approvals", label: "Approvals" },
];

export const KNOWLEDGE_LINKS: readonly ModeLink[] = [
  { href: "/documents", label: "Documents" },
  { href: "/graph", label: "Connections" },
  { href: "/analytics", label: "Analytics" },
];

function matches(path: string, route: string): boolean {
  if (route === "/") return path === "/";
  return path === route || path.startsWith(`${route}/`);
}

/** Which top-bar mode a pathname belongs to. `/graph` is Knowledge; `/graphs` is Explore. */
export function modeForPath(path: string): ModeId | null {
  const bare = (path.split("?")[0]?.split("#")[0] ?? "").trim();
  const normalized = bare.length > 1 && bare.endsWith("/") ? bare.slice(0, -1) : bare || "/";
  for (const mode of MODES) {
    if (mode.routes.some((route) => matches(normalized, route))) return mode.id;
  }
  return null;
}
