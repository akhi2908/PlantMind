import type { Level } from "@/lib/hierarchy";

const PATHS: Record<Level, string> = {
  site: "M2.5 13.5V7.2L5.5 5.2 8.5 7.2v6.3M8.5 13.5V5.4L11.5 3.5 14.5 5.4v8.1M1.5 13.5h13",
  plant: "M2 13.5V8h3.2L7.2 5v3H14v5.5M11.2 8V3.2M1.5 13.5h13",
  unit: "M2.5 3.5h11v9h-11zM2.5 7h11M8 7v5.5",
  equipment: "M2 6.2h7.6v5.4H2zM5.8 6.2V4M9.6 7.6h4M9.6 10.2h4",
  component: "M8 2.4 13 5.2v5.6L8 13.6 3 10.8V5.2zM8 6.2v3.6",
  tag: "M2 4h6.2L13.2 8 8.2 12H2z",
};

const PX: Record<"sm" | "md" | "lg", number> = { sm: 14, md: 16, lg: 20 };

export function HierIcon({ level, size = "md" }: { level: Level; size?: "sm" | "md" | "lg" }) {
  const px = PX[size];
  return (
    <svg
      className={`hier-icon ${size}`}
      viewBox="0 0 16 16"
      width={px}
      height={px}
      aria-hidden
    >
      <path d={PATHS[level]} fill="none" stroke="currentColor" strokeWidth="1.35" strokeLinecap="round" strokeLinejoin="round" />
      {level === "tag" && <circle cx="5" cy="8" r="0.7" fill="currentColor" />}
      {level === "equipment" && <circle cx="5.8" cy="8.9" r="1.15" fill="none" stroke="currentColor" strokeWidth="1.35" />}
    </svg>
  );
}
