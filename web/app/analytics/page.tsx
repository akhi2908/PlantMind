"use client";

import Link from "next/link";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Loading } from "@/components/ui";
import { KINDS, type AlertKind } from "@/lib/format";
import { kpiOff } from "@/lib/attention";
import { alertTouchesScope, caseTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { useApi } from "@/lib/session";
import type { Alert, CaseSummary, Kpi } from "@/lib/types";

type Dest = {
  href: string;
  title: string;
  blurb: string;
  edge: string;
  count: number | null;
  countLabel: string;
};

function countActive(alerts: Alert[], kind: AlertKind): number {
  return alerts.filter((a) => a.kind === kind && a.active).length;
}

function Destinations({ items }: { items: Dest[] }) {
  return (
    <div className="analytics-dests" role="list">
      {items.map((d) => (
        <Link key={d.href + d.title} href={d.href} className={`analytics-dest edge-${d.edge}`} role="listitem">
          <div className="analytics-dest-top">
            <span className="analytics-dest-title">{d.title}</span>
            {d.count != null && (
              <span className="analytics-dest-count" title={d.countLabel}>
                {d.count}
              </span>
            )}
          </div>
          <p className="analytics-dest-blurb">{d.blurb}</p>
          <span className="analytics-dest-cta">Open →</span>
        </Link>
      ))}
    </div>
  );
}

export default function AnalyticsPage() {
  const { scope } = useHierarchyPin();
  const alerts = useApi<{ alerts: Alert[] }>("/alerts?limit=1000");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const kpis = useApi<{ kpis: Kpi[] }>("/kpis?hours=72");

  if (!alerts.data || !cases.data || !kpis.data) {
    return <Loading error={alerts.error || cases.error || kpis.error} />;
  }

  const list = scope
    ? alerts.data.alerts.filter((a) => alertTouchesScope(a, scope))
    : alerts.data.alerts;
  const openCases = (scope
    ? cases.data.cases.filter((c) => caseTouchesScope(c, scope))
    : cases.data.cases
  ).filter((c) => c.status === "open" || c.status === "investigating");
  const kpiList = scope
    ? kpis.data.kpis.filter((k) => scope.plants.has(k.plant))
    : kpis.data.kpis;
  const off = kpiList.filter(kpiOff);
  const activeFaults = countActive(list, "fault");
  const activeLoops = countActive(list, "control_loop");
  const activeDq = countActive(list, "data_quality");
  const activeUpstream = countActive(list, "upstream");
  const activeOperator = countActive(list, "operator");
  const activeAll = list.filter((a) => a.active).length;

  const dests: Dest[] = [
    {
      href: "/alerts?kind=fault&active=1",
      title: KINDS.fault.label,
      blurb: "Unexplained process deviations. High-confidence matches can open a case.",
      edge: "fault",
      count: activeFaults,
      countLabel: "active faults",
    },
    {
      href: "/alerts?kind=control_loop&active=1",
      title: KINDS.control_loop.label,
      blurb: "Saturation, oscillation and valve-tracking on controllers — soft signals before a case.",
      edge: "control_loop",
      count: activeLoops,
      countLabel: "active control-loop alerts",
    },
    {
      href: "/alerts?kind=data_quality&active=1",
      title: KINDS.data_quality.label,
      blurb: "Outages, stuck values and spikes. Fix the measurement before chasing the process.",
      edge: "data_quality",
      count: activeDq,
      countLabel: "active data-quality alerts",
    },
    {
      href: "/alerts?kind=upstream,operator",
      title: "Explained alerts",
      blurb: "Attributed to a feeding plant or an operator setpoint/mode change — not a local fault.",
      edge: "upstream",
      count: activeUpstream + activeOperator,
      countLabel: "upstream and operator alerts",
    },
    {
      href: "/cases",
      title: "Cases",
      blurb: "Investigations opened when unexplained alerts match a failure-mode signature, with remaining life when estimated.",
      edge: "case",
      count: openCases.length,
      countLabel: "open cases",
    },
    {
      href: "/plant",
      title: "Plant KPIs",
      blurb: "Pack KPIs on the plant hierarchy — off-target values feed Attention and the plant pulse.",
      edge: "kpi",
      count: off.length,
      countLabel: "off-target KPIs",
    },
    {
      href: "/",
      title: "Attention map",
      blurb: "Spatial view of criticality and pinned work on the process schematic.",
      edge: "map",
      count: null,
      countLabel: "",
    },
    {
      href: "/graph",
      title: "Knowledge graph",
      blurb: "Neighborhood around an alert, equipment or case — how signals connect.",
      edge: "graph",
      count: null,
      countLabel: "",
    },
  ];

  return (
    <div className="analytics-home">
      <PinnedFilterBanner />
      <header className="analytics-head">
        <h1 className="canvas-title">Analytics</h1>
        <p className="canvas-lede">
          Detectors run on live plant data and write alerts into the graph. Unexplained faults that match a
          failure-mode signature open cases; pack KPIs sit on the plant hierarchy.
        </p>
      </header>

      <div className="pulse-strip analytics-pulse" aria-label="Analytics pulse">
        <span className="pulse-label">Pulse</span>
        <span className="pulse-summary">
          {activeAll} active alerts · {openCases.length} open cases · {off.length} KPIs off target
        </span>
        <div className="pulse-kpis">
          <div className={`pulse-kpi${activeFaults ? " off" : ""}`}>
            <span className="kpi-label">Faults</span>
            <span className="kpi-val">{activeFaults}</span>
          </div>
          <div className={`pulse-kpi${activeLoops ? " off" : ""}`}>
            <span className="kpi-label">Loops</span>
            <span className="kpi-val">{activeLoops}</span>
          </div>
          <div className={`pulse-kpi${activeDq ? " off" : ""}`}>
            <span className="kpi-label">Data quality</span>
            <span className="kpi-val">{activeDq}</span>
          </div>
          <div className={`pulse-kpi${off.length ? " off" : ""}`}>
            <span className="kpi-label">KPIs off</span>
            <span className="kpi-val">{off.length}</span>
          </div>
        </div>
      </div>

      <section className="analytics-pipeline" aria-label="What runs">
        <h2>What runs</h2>
        <ol className="analytics-steps">
          <li>
            <span className="mono">baseline</span> deviation, control-loop and data-quality detectors find tag episodes
          </li>
          <li>Episodes on the same equipment become one alert with suggested failure modes</li>
          <li>Operator actions and feeding-plant events explain some alerts; the rest may open a case</li>
          <li>Pack KPIs evaluate on the clock-capped historian — off-target values surface on Plant and Attention</li>
        </ol>
      </section>

      <section aria-label="Open analytics">
        <h2>Open</h2>
        <p className="muted small analytics-open-lede">Live surfaces — not stubs. Counts are as of this session&apos;s plant clock.</p>
        <Destinations items={dests} />
      </section>
    </div>
  );
}
