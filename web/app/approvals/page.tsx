"use client";
// Approvals inbox. Everyone sees proposals; only approvers can approve or reject (the API enforces it too).
import { useMemo, useState } from "react";
import { useApi, useSession } from "@/lib/session";
import { enc, fmtTime } from "@/lib/format";
import { proposalTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { Proposal } from "@/lib/types";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Confidence, Empty, Loading, NodeLink, StatusBadge } from "@/components/ui";

const TABS = ["pending", "approved", "rejected", "expired", "applied"] as const;

function Card({ p, canDecide, onDone }: { p: Proposal; canDecide: boolean; onDone: () => void }) {
  const { api } = useSession();
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const decide = async (decision: "approve" | "reject") => {
    setBusy(true);
    setErr(null);
    try {
      await api(`/proposals/${enc(p.id)}/decision`, { method: "POST", body: JSON.stringify({ decision, note: note || null }) });
      onDone();
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="card proposal">
      <div className="row">
        <strong>{p.title}</strong> <StatusBadge status={p.status} /> <span className="badge">{p.kind.replace("_", " ")}</span>
        <span className="grow" />
        <span className="muted small">{p.id}</span>
      </div>
      <p>{p.reason}</p>
      <div className="small muted">
        proposed {fmtTime(p.time)} by {p.requested_by ?? "–"} · confidence <Confidence value={p.confidence} />
        {p.estimated_cost != null && <> · estimated cost {p.estimated_cost.toLocaleString()}</>}
        {p.expires_at && p.status === "pending" && <> · expires {fmtTime(p.expires_at)}</>}
        {p.case_id && <> · for <NodeLink id={p.case_id} label={p.case_id} /></>}
        {p.work_order_id && <> · became <NodeLink id={p.work_order_id} label={p.work_order_id} /></>}
      </div>
      {Object.keys(p.payload ?? {}).length > 0 && <pre className="payload">{JSON.stringify(p.payload, null, 2)}</pre>}
      {p.decided_by && <div className="small">decided by {p.decided_by} at {fmtTime(p.decided_at)}</div>}
      {(p.status === "approved" || p.status === "applied") && p.attributes?.log && (
        <div className={`small${p.attributes.plant === "rejected" ? " error" : ""}`}>
          {p.attributes.log}{p.applied_at && <> at {fmtTime(p.applied_at)}</>}
        </div>
      )}
      {p.status === "pending" && (
        canDecide ? (
          <div className="row">
            <input value={note} onChange={(e) => setNote(e.target.value)} placeholder="Note (optional)" />
            <button className="primary" disabled={busy} onClick={() => decide("approve")}>Approve</button>
            <button className="danger" disabled={busy} onClick={() => decide("reject")}>Reject</button>
          </div>
        ) : <div className="muted small">Only approvers can approve or reject.</div>
      )}
      {err && <div className="error small">{err}</div>}
    </div>
  );
}

export default function ApprovalsPage() {
  const { me, refresh } = useSession();
  const { scope } = useHierarchyPin();
  const [tab, setTab] = useState<(typeof TABS)[number]>("pending");
  const { data, error } = useApi<{ proposals: Proposal[] }>("/proposals");
  const scoped = useMemo(() => {
    const rows = data?.proposals ?? [];
    if (!scope) return rows;
    return rows.filter((p) => proposalTouchesScope(p, scope));
  }, [data, scope]);
  const counts = Object.fromEntries(TABS.map((t) => [t, scoped.filter((p) => p.status === t).length]));
  const list = scoped.filter((p) => p.status === tab);
  return (
    <div>
      <h1>Approvals</h1>
      <PinnedFilterBanner />
      <p className="muted">
        Agents propose work orders, setpoint changes and schedule changes; a person with the approver role signs them off.
        Unhandled proposals expire after 24 h of plant time. Approved setpoint changes are logged, not sent to the plant.
      </p>
      <div className="tabs">
        {TABS.map((t) => (
          <button key={t} className={t === tab ? "on" : ""} onClick={() => setTab(t)}>
            {t} <span className="count">{counts[t]}</span>
          </button>
        ))}
      </div>
      {!data ? <Loading error={error} /> : list.length === 0 ? <Empty>No {tab} proposals at this plant time.</Empty> :
        list.map((p) => <Card key={p.id} p={p} canDecide={!!me?.is_approver} onDone={refresh} />)}
    </div>
  );
}
