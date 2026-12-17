"use client";
import Link from "next/link";
import { useMemo } from "react";
import { useApi } from "@/lib/session";
import { enc, fmtTime } from "@/lib/format";
import { caseTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { CaseSummary } from "@/lib/types";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Confidence, Empty, Loading, StatusBadge } from "@/components/ui";

export default function CasesPage() {
  const { scope } = useHierarchyPin();
  const { data, error } = useApi<{ cases: CaseSummary[] }>("/cases");
  const cases = useMemo(() => {
    const rows = data?.cases ?? [];
    if (!scope) return rows;
    return rows.filter((c) => caseTouchesScope(c, scope));
  }, [data, scope]);
  if (!data) return <Loading error={error} />;
  return (
    <div>
      <h1>Cases</h1>
      <PinnedFilterBanner />
      <p className="muted">Investigations opened when unexplained alerts match a failure-mode signature.</p>
      {cases.length === 0 && <Empty>No cases yet at this plant time. Try “Next case” in the clock bar.</Empty>}
      {cases.length > 0 && (
        <table className="list">
          <thead>
            <tr><th>Case</th><th>Plant</th><th>Equipment</th><th>Suspected failure mode</th><th>Opened</th><th>Status</th><th>Remaining life</th></tr>
          </thead>
          <tbody>
            {cases.map((c) => (
              <tr key={c.id}>
                <td><Link href={`/cases/${enc(c.id)}`}>{c.title}</Link><div className="muted small">{c.id}</div></td>
                <td><span className="badge plant">{c.plant}</span></td>
                <td>{c.equipment.map((e) => e.label).join(", ")}</td>
                <td>{c.suspected_failure_modes.slice(0, 1).map((f) => (
                  <span key={f.id}>{f.label} <Confidence value={f.confidence} /></span>))}</td>
                <td className="small">{fmtTime(c.opened_at)}</td>
                <td><StatusBadge status={c.status} /></td>
                <td className="small">{c.remaining_life?.hours_left != null ? `${Math.round(c.remaining_life.hours_left)} h` : "–"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
