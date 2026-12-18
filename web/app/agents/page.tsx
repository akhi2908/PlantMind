"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { AgentBadge } from "@/components/AgentBadge";
import { useChat } from "@/components/Chat";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, Loading, StatusBadge } from "@/components/ui";
import { agentCases, agentLabel, pendingByAgent, proposalAgent } from "@/lib/agents";
import { useAuthState } from "@/lib/auth";
import { enc, fmtTime } from "@/lib/format";
import { caseTouchesScope, proposalTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { useApi, useSession } from "@/lib/session";
import type { AgentInfo, CaseSummary, Proposal } from "@/lib/types";

function capabilityLine(a: AgentInfo): string {
  const bits: string[] = ["Ready"];
  if (a.can_propose) bits.push("can propose");
  if (a.can_open_case) bits.push("opens cases");
  if (a.plant_worker) bits.push("plant worker");
  if (!a.can_propose && !a.can_open_case) bits.push("read & coordinate");
  return bits.join(" · ");
}

function askPrompt(a: AgentInfo): string {
  if (a.name === "diagnostics") {
    return "What needs investigation right now? Cite alerts, trends and manuals.";
  }
  if (a.name === "reliability") {
    return "Which open cases need a work order, and why? Check remaining life and past work.";
  }
  if (a.name === "operations") {
    return "What is happening in the plant now that an operator should know?";
  }
  return "What needs attention across the plant? Summarise open cases and pending proposals.";
}

export default function AgentsPage() {
  const auth = useAuthState();
  const { me } = useSession();
  const { ask } = useChat();
  const { scope } = useHierarchyPin();
  const [roster, setRoster] = useState<AgentInfo[] | null>(null);
  const [rosterErr, setRosterErr] = useState<string | null>(null);
  const proposals = useApi<{ proposals: Proposal[] }>("/proposals");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const token = await auth.getToken();
        const res = await fetch("/api/agents", {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (!res.ok) throw new Error(res.statusText || `HTTP ${res.status}`);
        const data = (await res.json()) as AgentInfo[];
        if (!cancelled) {
          setRoster(data);
          setRosterErr(null);
        }
      } catch (e) {
        if (!cancelled) setRosterErr(e instanceof Error ? e.message : String(e));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [auth]);

  const allProposals = proposals.data?.proposals ?? [];
  // Roster pending chips stay plant-wide; strips / pulse honor hierarchy scope.
  const list = useMemo(() => {
    if (!scope) return allProposals;
    return allProposals.filter((p) => proposalTouchesScope(p, scope));
  }, [allProposals, scope]);
  const pending = useMemo(() => list.filter((p) => p.status === "pending"), [list]);
  const recent = useMemo(() => list.slice(0, 8), [list]);
  const byAgent = useMemo(() => pendingByAgent(allProposals), [allProposals]);
  const opened = useMemo(() => {
    const agentOpened = agentCases(cases.data?.cases ?? []);
    const scoped = scope ? agentOpened.filter((c) => caseTouchesScope(c, scope)) : agentOpened;
    return scoped.slice(0, 6);
  }, [cases.data, scope]);
  const canDecide = !!me?.is_approver;
  const loadedPlant = (proposals.data != null || proposals.error != null) && (cases.data != null || cases.error != null);

  if (!roster && !rosterErr) return <Loading />;
  if (rosterErr && !roster) return <Loading error={rosterErr} />;

  return (
    <div className="agents-home">
      <PinnedFilterBanner />
      <header className="agents-hero">
        <div>
          <h1 className="canvas-title">Agents</h1>
          <p className="canvas-lede">Who runs the plant with you — roster, proposals, and a door into Approvals</p>
        </div>
        <div className="agents-hero-actions">
          <button
            type="button"
            className="primary"
            onClick={() => ask("What needs attention across the plant? Summarise open cases and pending proposals.")}
          >
            Ask the chief
          </button>
          <Link href="/usage" className="btn-ghost">Usage →</Link>
          <Link href="/approvals" className={pending.length && canDecide ? "btn" : "btn-ghost"}>
            {canDecide ? (pending.length ? `Review ${pending.length} pending →` : "Approvals →") : "View approvals →"}
          </Link>
        </div>
      </header>

      <div className="pulse-strip agents-pulse" aria-label="Agent activity">
        <span className="pulse-label">Activity</span>
        <span className="pulse-summary">
          {pending.length} pending · {opened.length} agent cases
          {canDecide && pending.length > 0 ? " · needs your decision" : ""}
        </span>
        <span className="muted small">Shared plant records · as of your live clock</span>
      </div>

      <section className="agents-section">
        <h2 className="agents-section-title">Roster</h2>
        <p className="muted small agents-section-lede">
          Four agents share one tool set. The chief allocates budget and routes unless you ask a named agent.
        </p>
        <div className="agents-roster">
          {(roster ?? []).map((a) => {
            const pendingN = byAgent[a.name] ?? 0;
            return (
              <article key={a.name} className="agent-row" data-propose={a.can_propose ? "true" : "false"}>
                <div className="agent-row-main">
                  <div className="agent-row-head">
                    <h3>{a.title}</h3>
                    <span className="badge mono">{a.name}</span>
                    {a.plant_worker && <span className="badge agent-plant">plant worker</span>}
                  </div>
                  <p className="agent-covers">{a.covers}</p>
                  <div className="agent-caps muted small">{capabilityLine(a)}</div>
                </div>
                <div className="agent-row-actions">
                  {pendingN > 0 && (
                    <Link href="/approvals" className="agent-pending-chip">
                      {pendingN} pending
                    </Link>
                  )}
                  <button type="button" className="primary" onClick={() => ask(askPrompt(a), a.name)}>
                    Ask
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      </section>

      <div className="agents-split">
        <section className="agents-section">
          <div className="agents-section-head">
            <h2 className="agents-section-title">Recent proposals</h2>
            <Link href="/approvals" className="small">All approvals →</Link>
          </div>
          {!loadedPlant ? (
            <Loading error={proposals.error} />
          ) : recent.length === 0 ? (
            <Empty>No proposals at this plant time yet. Ask reliability or operations when evidence supports an action.</Empty>
          ) : (
            <ul className="agents-list">
              {recent.map((p) => {
                const who = proposalAgent(p);
                return (
                  <li key={p.id} className="agents-list-item">
                    <div className="row" style={{ margin: 0 }}>
                      <Link href="/approvals"><strong>{p.title}</strong></Link>
                      <StatusBadge status={p.status} />
                      <span className="badge">{p.kind.replace(/_/g, " ")}</span>
                      <AgentBadge actor={who ? `agent:${who}` : p.actor} source={p.source} />
                      <span className="grow" />
                      <span className="muted small">{fmtTime(p.time)}</span>
                    </div>
                    <div className="muted small">
                      {agentLabel(roster ?? [], who)}
                      {p.requested_by && who == null ? ` · ${p.requested_by}` : ""}
                      {p.case_id ? <> · <Link href={`/cases/${enc(p.case_id)}`}>{p.case_id}</Link></> : null}
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </section>

        <section className="agents-section">
          <div className="agents-section-head">
            <h2 className="agents-section-title">Agent-opened cases</h2>
            <Link href="/cases" className="small">All cases →</Link>
          </div>
          {!loadedPlant ? (
            <Loading error={cases.error} />
          ) : opened.length === 0 ? (
            <Empty>
              No cases opened by agents at this clock. Most cases come from analytics; diagnostics opens one when a fault has no case yet.
            </Empty>
          ) : (
            <ul className="agents-list">
              {opened.map((c) => (
                <li key={c.id} className="agents-list-item">
                  <div className="row" style={{ margin: 0 }}>
                    <Link href={`/cases/${enc(c.id)}`}><strong>{c.title}</strong></Link>
                    <StatusBadge status={c.status} />
                    <AgentBadge actor={c.actor} source={c.source} />
                    <span className="grow" />
                    <span className="muted small">{fmtTime(c.opened_at)}</span>
                  </div>
                  <div className="muted small">
                    {c.equipment.map((e) => e.label).join(", ") || "—"}
                    {c.plant ? <> · <span className="badge plant">{c.plant}</span></> : null}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
