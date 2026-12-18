"use client";
// Inline editor for the pack analytics section behind an alert's detector.
import { useEffect, useState } from "react";
import { ApiError, useSession } from "@/lib/session";
import type { AnalyticsDetector } from "@/lib/types";
import { useChat } from "./Chat";

export function AnalyticsTune({
  plant,
  detector,
  why,
  onClose,
}: {
  plant: string;
  detector: string;
  why?: string | null;
  onClose: () => void;
}) {
  const { api } = useSession();
  const { ask } = useChat();
  const [data, setData] = useState<AnalyticsDetector | null>(null);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setError(null);
    setSaved(false);
    const q = new URLSearchParams({ plant, detector });
    api<AnalyticsDetector>(`/analytics/detector?${q}`)
      .then((d) => {
        if (cancelled) return;
        setData(d);
        const next: Record<string, string> = {};
        for (const [k, v] of Object.entries(d.fields)) next[k] = v == null ? "" : String(v);
        setDraft(next);
      })
      .catch((e: unknown) => {
        if (cancelled) return;
        if (e instanceof ApiError && e.status === 404) setError("Unknown plant or detector");
        else setError(e instanceof Error ? e.message : "Failed to load analytics");
      });
    return () => {
      cancelled = true;
    };
  }, [api, plant, detector]);

  const save = async () => {
    if (!data) return;
    setSaving(true);
    setError(null);
    setSaved(false);
    try {
      const fields: Record<string, string | number> = {};
      for (const [k, raw] of Object.entries(draft)) {
        const trimmed = raw.trim();
        if (trimmed === "") continue;
        const asNum = Number(trimmed);
        fields[k] = Number.isFinite(asNum) && /^-?\d+(\.\d+)?$/.test(trimmed) ? asNum : trimmed;
      }
      const q = new URLSearchParams({ plant, detector });
      const next = await api<AnalyticsDetector>(`/analytics/detector?${q}`, {
        method: "PUT",
        body: JSON.stringify({ fields }),
      });
      setData(next);
      setSaved(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Save failed");
    } finally {
      setSaving(false);
    }
  };

  const propose = () => {
    const lines = Object.entries(draft)
      .map(([k, v]) => `  ${k}: ${v}`)
      .join("\n");
    ask(
      `Please retune the ${detector} analytics for plant ${plant}.\nWhy it fired: ${why ?? "—"}\nProposed pack settings (${data?.section ?? "section"}):\n${lines}\nUpdate pack.yaml analytics and confirm the effect on this alert.`,
    );
  };

  return (
    <div className="analytics-tune" role="dialog" aria-label={`Edit ${detector} analytics`}>
      <div className="analytics-tune-head">
        <strong>Edit analytics</strong>
        <button type="button" className="link tiny" onClick={onClose}>
          Close
        </button>
      </div>
      <p className="small">
        <span className="mono">{detector.replace(/_/g, " ")}</span>
        {data?.section && data.section !== detector && (
          <span className="muted"> · section {data.section}</span>
        )}
        {plant && <span className="muted"> · plant {plant}</span>}
      </p>
      {data?.help && <p className="muted small">{data.help}</p>}
      {why && (
        <p className="small">
          <span className="muted">Why it fired:</span> {why}
        </p>
      )}
      {error && <p className="error small">{error}</p>}
      {!data && !error && <p className="muted small">Loading settings…</p>}
      {data && (
        <>
          <div className="analytics-tune-fields">
            {Object.keys(draft).length === 0 ? (
              <p className="muted small">No scalar pack settings for this detector.</p>
            ) : (
              Object.keys(draft).map((k) => (
                <label key={k} className="small analytics-tune-field">
                  <span className="mono">{k}</span>
                  <input
                    value={draft[k]}
                    onChange={(e) => setDraft((d) => ({ ...d, [k]: e.target.value }))}
                    aria-label={k}
                  />
                  {data.overrides.includes(k) && <span className="muted">overridden</span>}
                </label>
              ))
            )}
          </div>
          <div className="analytics-tune-actions">
            <button type="button" className="primary tiny" disabled={saving} onClick={save}>
              {saving ? "Saving…" : "Save overrides"}
            </button>
            <button type="button" className="tiny" onClick={propose}>
              Propose via agent
            </button>
            {saved && <span className="muted small">Saved (demo overrides; pack YAML is source of truth).</span>}
          </div>
          <p className="muted small mono">{data.pack_path}</p>
        </>
      )}
    </div>
  );
}
