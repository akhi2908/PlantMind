"use client";

import Link from "next/link";
import { ModeNav } from "@/components/ModeNav";
import { Loading } from "@/components/ui";
import { showValue, type AnalyticsModel } from "@/lib/analyticsModels";
import { KNOWLEDGE_LINKS } from "@/lib/modes";
import { useApi } from "@/lib/session";

export default function AnalyticsPage() {
  const models = useApi<{ models: AnalyticsModel[] }>("/analytics/models");
  if (!models.data) {
    return (
      <>
        <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
        <Loading error={models.error} />
      </>
    );
  }

  return (
    <div className="analytics-home">
      <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
      <header className="analytics-head">
        <h1 className="canvas-title">Analytics</h1>
        <p className="canvas-lede">
          The models that write alerts. Each one runs on plant data and raises an alert when its condition holds.
          Edit a model to change the parameters the next analytics run uses.
        </p>
      </header>

      <div className="analytics-models" role="list">
        {models.data.models.map((m) => (
          <article key={m.id} className={`analytics-model edge-${m.edge}`} role="listitem">
            <div className="analytics-model-head">
              <div>
                <h2>
                  {m.name}
                  {m.edited && <span className="badge analytics-edited">Edited</span>}
                </h2>
                <span className="badge mono">{m.method}</span>
              </div>
              <Link className="btn" href={`/analytics/${m.id}`}>
                Edit
              </Link>
            </div>
            <p className="analytics-detects">{m.detects}</p>
            <p className="analytics-writes">{m.writes}</p>
            <dl className="analytics-keys">
              {m.parameters.filter((p) => p.key).map((p) => (
                <div key={p.name}>
                  <dt>{p.label}</dt>
                  <dd className={p.edited ? "edited" : undefined}>{showValue(p.value)}</dd>
                </div>
              ))}
            </dl>
          </article>
        ))}
      </div>
    </div>
  );
}
