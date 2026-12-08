"use client";
// One alert: kind colour, what it fired on, and for explained alerts what explains them (operator change or a
// feeding plant), shown as explained rather than as a fault.
import { fmtNum, fmtTime } from "@/lib/format";
import type { Alert } from "@/lib/types";
import { Confidence, KindBadge, NodeLink } from "./ui";

export function AlertRow({ a, compact = false }: { a: Alert; compact?: boolean }) {
  return (
    <div className={`alert-row kindborder-${a.kind}${a.active ? "" : " cleared"}`}>
      <div className="alert-head">
        <KindBadge kind={a.kind} />
        <span className={`sev sev-${a.severity}`}>{a.severity}</span>
        <span className="muted small">{fmtTime(a.time)}</span>
        {a.plant && <span className="badge plant">{a.plant}</span>}
        {!a.active && <span className="muted small">cleared {fmtTime(a.cleared_at)}</span>}
        <span className="grow" />
        <span className="muted small">{a.id.replace("alert:", "")}</span>
      </div>
      <div className="alert-msg">{a.message}</div>
      {!compact && (
        <div className="alert-meta small">
          {a.equipment && (
            <span>
              on <NodeLink id={a.equipment.id} label={a.equipment.label} />
            </span>
          )}
          {a.suggested_failure_modes.length > 0 && a.kind === "fault" && (
            <span>
              suggests{" "}
              {a.suggested_failure_modes.map((f) => (
                <span key={f.id} className="fm">
                  <NodeLink id={f.id} label={f.label} /> <Confidence value={f.confidence} />
                </span>
              ))}
            </span>
          )}
          {a.case_id && (
            <span>
              opened <NodeLink id={a.case_id} label={a.case_id.replace("case:", "")} />
            </span>
          )}
        </div>
      )}
      {a.explained_by.length > 0 && (
        <div className="explained small">
          <strong>{a.kind === "upstream" ? "Attributed to an upstream plant:" : "Explained by:"}</strong>
          <ul>
            {a.explained_by.map((x) => (
              <li key={x.id}>
                {x.kind === "operator_action" ? (
                  <>
                    operator changed <NodeLink id={x.id} label={x.label} /> {x.plant && <span className="badge plant">{x.plant}</span>}{" "}
                    {x.previous != null && x.value != null && (
                      <>from {fmtNum(x.previous)} to {fmtNum(x.value)} </>
                    )}
                  </>
                ) : (
                  <>
                    earlier alert {x.plant && <span className="badge plant">{x.plant}</span>} <NodeLink id={x.id} label={x.label} />{" "}
                  </>
                )}
                {x.lag_minutes != null && <span className="muted">({x.lag_minutes} min before)</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
