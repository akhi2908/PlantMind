"use client";
import Link from "next/link";
import { KINDS, enc, type AlertKind } from "@/lib/format";
import type { ReactNode } from "react";

export function KindBadge({ kind, title }: { kind: AlertKind | "ok"; title?: string }) {
  return (
    <span className={`badge kind-${kind}`} title={title ?? KINDS[kind].help}>
      {KINDS[kind].label}
    </span>
  );
}

export function StatusBadge({ status }: { status: string | null | undefined }) {
  return <span className={`badge status-${status ?? "unknown"}`}>{status ?? "–"}</span>;
}

export function NodeLink({ id, label, children }: { id: string; label?: string; children?: ReactNode }) {
  const t = id.split(":")[0];
  const href =
    t === "case" ? `/cases?id=${enc(id)}` : t === "doc" ? `/documents/${enc(id)}` : `/graph?node=${enc(id)}`;
  return (
    <Link href={href} className="nodelink" title={id}>
      {children ?? label ?? id}
    </Link>
  );
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="empty">{children}</div>;
}

export function Loading({ error }: { error?: string | null }) {
  return error ? <div className="error">Error: {error}</div> : <div className="muted pad">Loading…</div>;
}

export function Confidence({ value }: { value: number | null | undefined }) {
  if (value === null || value === undefined) return null;
  return (
    <span className="conf" title="confidence">
      <span className="conf-bar" style={{ width: `${Math.round(value * 100)}%` }} />
      <span className="conf-text">{Math.round(value * 100)}%</span>
    </span>
  );
}
