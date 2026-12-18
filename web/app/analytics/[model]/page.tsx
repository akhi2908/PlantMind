"use client";

import Link from "next/link";
import { use, useEffect, useState } from "react";
import { ModeNav } from "@/components/ModeNav";
import { Loading } from "@/components/ui";
import { KNOWLEDGE_LINKS } from "@/lib/modes";
import { showValue, type AnalyticsModel, type ModelParameter } from "@/lib/analyticsModels";
import { useSession } from "@/lib/session";

function groupsOf(parameters: ModelParameter[]): { group: string; fields: ModelParameter[] }[] {
  const out: { group: string; fields: ModelParameter[] }[] = [];
  for (const p of parameters) {
    const last = out[out.length - 1];
    if (last && last.group === p.group) last.fields.push(p);
    else out.push({ group: p.group, fields: [p] });
  }
  return out;
}

export default function EditModelPage({ params }: { params: Promise<{ model: string }> }) {
  const modelId = decodeURIComponent(use(params).model);
  const { api } = useSession();
  const [model, setModel] = useState<AnalyticsModel | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [notice, setNotice] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setModel(null);
    setError(null);
    setNotice(null);
    api<AnalyticsModel>(`/analytics/models/${encodeURIComponent(modelId)}`)
      .then((m) => {
        if (cancelled) return;
        setModel(m);
        setDraft(Object.fromEntries(m.parameters.map((p) => [p.name, showValue(p.value)])));
      })
      .catch((e) => {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      });
    return () => {
      cancelled = true;
    };
  }, [api, modelId]);

  if (!model) {
    return (
      <>
        <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
        <Loading error={error} />
      </>
    );
  }

  const apply = (m: AnalyticsModel, message: string) => {
    setModel(m);
    setDraft(Object.fromEntries(m.parameters.map((p) => [p.name, showValue(p.value)])));
    setNotice(message);
    setError(null);
  };

  const save = async () => {
    const fields: Record<string, string | number> = {};
    for (const p of model.parameters) {
      const raw = (draft[p.name] ?? "").trim();
      if (!raw) {
        setError(`Enter a value for ${p.label}.`);
        setNotice(null);
        return;
      }
      if (p.kind === "duration") {
        fields[p.name] = raw;
      } else {
        const n = p.kind === "int" ? Number.parseInt(raw, 10) : Number(raw);
        if (!Number.isFinite(n)) {
          setError(`${p.label} needs a number.`);
          setNotice(null);
          return;
        }
        fields[p.name] = n;
      }
    }
    setSaving(true);
    try {
      const saved = await api<AnalyticsModel>(`/analytics/models/${encodeURIComponent(model.id)}`, {
        method: "PUT",
        body: JSON.stringify({ fields }),
      });
      apply(saved, "Saved. The next analytics run uses these values.");
    } catch (e) {
      setNotice(null);
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setSaving(false);
    }
  };

  const reset = async () => {
    setSaving(true);
    try {
      const saved = await api<AnalyticsModel>(`/analytics/models/${encodeURIComponent(model.id)}`, {
        method: "DELETE",
      });
      apply(saved, "Restored the pack values. The next analytics run uses them.");
    } catch (e) {
      setNotice(null);
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="analytics-home analytics-edit">
      <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
      <p className="small">
        <Link href="/analytics">← Analytics</Link>
      </p>
      <header className="analytics-head">
        <h1 className="canvas-title">
          {model.name}
          {model.edited && <span className="badge analytics-edited">Edited</span>}
        </h1>
        <span className="badge mono">{model.method}</span>
        <p className="analytics-detects">{model.detects}</p>
        <p className="analytics-writes">{model.writes}</p>
      </header>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void save();
        }}
      >
        {groupsOf(model.parameters).map((g) => (
          <section key={g.group} className="analytics-group">
            <h2>{g.group}</h2>
            {g.fields.map((p) => (
              <label key={p.name} className="analytics-field">
                <span className="analytics-field-label">
                  {p.label}
                  {p.edited && <span className="badge analytics-edited">edited</span>}
                </span>
                <input
                  value={draft[p.name] ?? ""}
                  inputMode={p.kind === "duration" ? "text" : "decimal"}
                  spellCheck={false}
                  aria-describedby={`${p.name}-help`}
                  onChange={(e) => setDraft((d) => ({ ...d, [p.name]: e.target.value }))}
                />
                <span id={`${p.name}-help`} className="analytics-field-help">
                  {p.help}
                  {p.edited && <span className="muted"> Pack value {showValue(p.pack_value)}.</span>}
                </span>
              </label>
            ))}
          </section>
        ))}

        {notice && <p className="analytics-notice" role="status">{notice}</p>}
        {error && <p className="error" role="alert">{error}</p>}

        <div className="analytics-actions">
          <button type="submit" className="primary" disabled={saving}>
            {saving ? "Saving…" : "Save"}
          </button>
          <button type="button" disabled={saving || !model.edited} onClick={() => void reset()}>
            Reset to pack values
          </button>
        </div>
        <p className="muted small analytics-save-note">
          A save applies to every plant the next time analytics runs. The pack file stays as committed.
          Durations are written like 30min, 2h or 3d.
        </p>
      </form>
    </div>
  );
}
