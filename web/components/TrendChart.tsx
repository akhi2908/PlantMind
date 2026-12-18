"use client";
// A small time-series chart (SVG): one line, min/max axis labels, optional vertical markers (e.g. alerts).
import { fmtDay, fmtNum, fmtTime, KINDS, type AlertKind } from "@/lib/format";
import { useEffect, useRef, useState } from "react";

export type Point = [string, number];

export function TrendChart({
  points,
  units,
  height = 120,
  markers = [],
  target,
  bare = false,
}: {
  points: Point[];
  units?: string;
  height?: number;
  markers?: {
    time: string;
    label: string;
    kind?: string;
    severity?: string;
    clearedAt?: string | null;
    source?: string | null;
  }[];
  target?: number | null;
  bare?: boolean; // sparkline: no axes or labels
}) {
  const [hover, setHover] = useState<number | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const [W, setW] = useState(600); // drawn at the container's pixel width, so text keeps its size
  useEffect(() => {
    if (!box.current) return;
    const ro = new ResizeObserver(([e]) => setW(Math.max(200, Math.round(e.contentRect.width))));
    ro.observe(box.current);
    return () => ro.disconnect();
  }, []);
  const H = height;
  const pad = bare ? { l: 2, r: 2, t: 2, b: 2 } : { l: 44, r: 8, t: 8, b: 18 };
  if (points.length < 2) return <div ref={box} className="muted chart-empty">Not enough data at this plant time</div>;
  const xs = points.map(([t]) => Date.parse(t));
  const ys = points.map(([, v]) => v);
  let lo = Math.min(...ys, ...(target != null ? [target] : []));
  let hi = Math.max(...ys, ...(target != null ? [target] : []));
  if (hi === lo) {
    hi += 1;
    lo -= 1;
  }
  const margin = (hi - lo) * 0.08;
  lo -= margin;
  hi += margin;
  const x0 = xs[0];
  const x1 = xs[xs.length - 1];
  const sx = (x: number) => pad.l + ((x - x0) / (x1 - x0 || 1)) * (W - pad.l - pad.r);
  const sy = (y: number) => pad.t + (1 - (y - lo) / (hi - lo)) * (H - pad.t - pad.b);
  const d = points.map((_, i) => `${i ? "L" : "M"}${sx(xs[i]).toFixed(1)},${sy(ys[i]).toFixed(1)}`).join("");
  const days: number[] = [];
  const start = new Date(x0);
  start.setUTCHours(0, 0, 0, 0);
  for (let t = start.getTime() + 86400000; t < x1; t += 86400000) days.push(t);
  const step = Math.max(1, Math.ceil(days.length / Math.max(2, Math.floor(W / 70))));
  const h = hover !== null ? points[hover] : null;
  const shown = markers.filter((m) => Date.parse(m.time) <= x1 && (m.clearedAt ? Date.parse(m.clearedAt) : x1) >= x0);
  const legend = [...new Set(shown.map((m) => m.kind).filter((k): k is AlertKind => !!k && k in KINDS))];
  return (
    <div ref={box}>
    <svg
      viewBox={`0 0 ${W} ${H}`} width={W} height={H}
      className="chart"
      onMouseLeave={() => setHover(null)}
      onMouseMove={(e) => {
        const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect();
        const x = x0 + (((e.clientX - r.left) / r.width) * W - pad.l) / (W - pad.l - pad.r) * (x1 - x0);
        let best = 0;
        for (let i = 1; i < xs.length; i++) if (Math.abs(xs[i] - x) < Math.abs(xs[best] - x)) best = i;
        setHover(best);
      }}
    >
      {!bare && <text x={pad.l - 4} y={pad.t + 8} className="axis" textAnchor="end">
        {fmtNum(hi)}
      </text>}
      {!bare && <text x={pad.l - 4} y={H - pad.b} className="axis" textAnchor="end">
        {fmtNum(lo)}
      </text>}
      {units && !bare && (
        <text x={4} y={H / 2} className="axis">
          {units}
        </text>
      )}
      {!bare && <line x1={pad.l} x2={W - pad.r} y1={H - pad.b} y2={H - pad.b} className="axisline" />}
      {!bare && days.filter((_, i) => i % step === 0).map((t) => (
        <g key={t}>
          <line x1={sx(t)} x2={sx(t)} y1={pad.t} y2={H - pad.b} className="grid" />
          <text x={sx(t)} y={H - 4} className="axis" textAnchor="middle">
            {fmtDay(new Date(t))}
          </text>
        </g>
      ))}
      {target != null && <line x1={pad.l} x2={W - pad.r} y1={sy(target)} y2={sy(target)} className="target" />}
      {shown.map((m, i) => {
          const t = Date.parse(m.time);
          const endMs = m.clearedAt ? Date.parse(m.clearedAt) : null;
          const c = endMs != null ? Math.min(endMs, x1) : t;
          const x = sx(Math.max(t, x0));
          const x2 = sx(Math.max(c, t));
          const kind = m.kind ?? "fault";
          const tip = [
            m.label,
            m.severity,
            m.source ? `source ${m.source}` : null,
            `start ${fmtTime(m.time)}`,
            m.clearedAt ? `end ${fmtTime(m.clearedAt)}` : "end open",
          ]
            .filter(Boolean)
            .join(" · ");
          return (
            <g key={`${m.time}-${i}`}>
              {x2 - x > 1 && (
                <rect x={x} y={pad.t} width={x2 - x} height={H - pad.t - pad.b} className={`alert-band kindfill-${kind}`}>
                  <title>{tip}</title>
                </rect>
              )}
              <line x1={sx(t)} x2={sx(t)} y1={pad.t} y2={H - pad.b}
                    className={`marker kindline-${kind} sev-${m.severity ?? "medium"}`}>
                <title>{tip}</title>
              </line>
              <polygon points={`${sx(t)},${pad.t} ${sx(t) - 4},${pad.t + 7} ${sx(t) + 4},${pad.t + 7}`}
                       className={`alert-tick kindfill-${kind}`}>
                <title>{tip}</title>
              </polygon>
              {endMs != null && endMs <= x1 && endMs >= x0 && (
                <line x1={sx(endMs)} x2={sx(endMs)} y1={pad.t} y2={H - pad.b} className="alert-band-end">
                  <title>{`end ${fmtTime(m.clearedAt)}`}</title>
                </line>
              )}
            </g>
          );
        })}
      <path d={d} className="line" />
      {h && !bare && (
        <g>
          <circle cx={sx(Date.parse(h[0]))} cy={sy(h[1])} r={3} className="dot" />
          <text x={W - pad.r} y={pad.t + 8} className="axis hovertext" textAnchor="end">
            {fmtTime(h[0])} · {fmtNum(h[1], 4)} {units}
          </text>
        </g>
      )}
    </svg>
    {!bare && legend.length > 0 && (
      <div className="trend-legend">
        {legend.map((k) => (
          <span key={k}><i className={`kindfill-${k}`} />{KINDS[k].label}</span>
        ))}
      </div>
    )}
    </div>
  );
}
