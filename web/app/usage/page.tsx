"use client";

import { useMemo, useState } from "react";
import { AgentBadge } from "@/components/AgentBadge";
import { Empty, Loading } from "@/components/ui";
import { fmtTime } from "@/lib/format";
import { useApi } from "@/lib/session";
import type { UsageReport } from "@/lib/types";

function usd(n: number): string {
  return `$${n.toFixed(2)}`;
}

function tokens(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}k`;
  return String(n);
}

function CapBar({ label, spent, cap }: { label: string; spent: number; cap: number }) {
  const pct = cap > 0 ? Math.min(100, (spent / cap) * 100) : 0;
  return (
    <div className="usage-cap">
      <div className="usage-cap-head">
        <strong>{label}</strong>
        <span className="mono small">{usd(spent)} / {usd(cap)}</span>
      </div>
      <div className="usage-bar" aria-hidden>
        <span className="usage-bar-fill" style={{ width: `${pct}%` }} />
      </div>
      <div className="muted small">{usd(Math.max(0, cap - spent))} remaining today</div>
    </div>
  );
}

export default function UsagePage() {
  const [days, setDays] = useState(7);
  const data = useApi<UsageReport>(`/usage?days=${days}`);
  const report = data.data;
  const totalTokens = useMemo(() => {
    if (!report) return 0;
    const t = report.total;
    return t.input_tokens + t.output_tokens + t.cache_read_input_tokens + t.cache_creation_input_tokens;
  }, [report]);

  return (
    <div className="usage-home">
      <header className="usage-hero">
        <div>
          <h1 className="canvas-title">Usage</h1>
          <p className="canvas-lede">
            How agent token spend is tracking against the daily chat and plant budgets
          </p>
        </div>
        <label className="usage-days">
          <span className="muted small">Window</span>
          <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
            <option value={1}>Today</option>
            <option value={7}>7 days</option>
            <option value={30}>30 days</option>
          </select>
        </label>
      </header>

      {!report && <Loading error={data.error} />}
      {report && (
        <>
          <section className="usage-caps" aria-label="Today&apos;s caps">
            <CapBar label="Your chat" spent={report.caps.chat_spent_usd} cap={report.caps.chat_usd} />
            <CapBar label="Plant agents" spent={report.caps.plant_spent_usd} cap={report.caps.plant_usd} />
            <div className="usage-cap usage-cap-total">
              <div className="usage-cap-head">
                <strong>Window total</strong>
                <span className="mono small">{usd(report.total.usd)}</span>
              </div>
              <div className="muted small">
                {report.total.calls} calls · {tokens(totalTokens)} tokens
              </div>
            </div>
          </section>

          <div className="usage-split">
            <section className="usage-section">
              <h2 className="usage-section-title">By agent</h2>
              {report.by_agent.length === 0 ? (
                <Empty>No LLM spend in this window yet.</Empty>
              ) : (
                <ul className="usage-list">
                  {report.by_agent.map((row) => (
                    <li key={row.agent} className="usage-list-item">
                      <div className="row" style={{ margin: 0 }}>
                        <AgentBadge actor={row.agent === "_unknown" ? null : `agent:${row.agent}`} />
                        {row.agent === "_unknown" && <span className="badge muted">unknown</span>}
                        <span className="grow" />
                        <span className="mono small">{usd(row.usd)}</span>
                      </div>
                      <div className="muted small">
                        {row.calls} calls · in {tokens(row.input_tokens)} · out {tokens(row.output_tokens)}
                        {row.cache_read_input_tokens
                          ? ` · cache ${tokens(row.cache_read_input_tokens)}`
                          : ""}
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="usage-section">
              <h2 className="usage-section-title">By day</h2>
              {report.by_day.length === 0 ? (
                <Empty>No daily totals yet.</Empty>
              ) : (
                <ul className="usage-list">
                  {[...report.by_day].reverse().map((row) => (
                    <li key={row.day} className="usage-list-item">
                      <div className="row" style={{ margin: 0 }}>
                        <strong className="mono">{row.day}</strong>
                        <span className="grow" />
                        <span className="mono small">{usd(row.usd)}</span>
                      </div>
                      <div className="muted small">
                        {row.calls} calls · {tokens(row.input_tokens + row.output_tokens)} tokens
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>

          <section className="usage-section">
            <h2 className="usage-section-title">Recent charges</h2>
            {report.recent.length === 0 ? (
              <Empty>No charges recorded.</Empty>
            ) : (
              <ul className="usage-list usage-recent">
                {report.recent.map((row, i) => (
                  <li key={`${row.time}-${i}`} className="usage-list-item">
                    <div className="row" style={{ margin: 0 }}>
                      <AgentBadge actor={row.agent ? `agent:${row.agent}` : null} />
                      <span className="badge muted">{row.job.startsWith("plant:") ? "plant" : "chat"}</span>
                      <span className="muted small grow">{row.note || row.model}</span>
                      <span className="mono small">{usd(row.usd)}</span>
                    </div>
                    <div className="muted small">
                      {fmtTime(row.time, true)} · in {tokens(row.input_tokens)} · out {tokens(row.output_tokens)}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}
    </div>
  );
}
