"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo } from "react";
import { AlertRow } from "@/components/AlertRow";
import { HierIcon } from "@/components/HierIcon";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Trend } from "@/components/EquipmentPanel";
import { TrendWindowControls } from "@/components/TrendWindowControls";
import { Loading, StatusBadge } from "@/components/ui";
import { enc, fmtNum, fmtTime } from "@/lib/format";
import {
  MAX_PLOT_TAGS,
  parseTagList,
  parseWindow,
  windowRange,
  writeGraphsParams,
  type GraphsWindow,
} from "@/lib/graphsUrl";
import {
  buildHierarchy,
  caseInScope,
  findNode,
  orderInScope,
  pathOf,
  workScope,
  type HierNode,
} from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { useApi, useSession } from "@/lib/session";
import { alertOverlaps } from "@/lib/trendWindow";
import type { Alert, CaseSummary, PlantView, Tag, WorkOrder } from "@/lib/types";

function plottable(tag: Tag | null | undefined): boolean {
  return !!tag && !["SP", "MODE"].includes(tag.role);
}

function tagsUnder(node: HierNode): Tag[] {
  const out: Tag[] = [];
  const walk = (n: HierNode) => {
    if (plottable(n.tag)) out.push(n.tag!);
    n.children.forEach(walk);
  };
  walk(node);
  return out;
}

/** Tags listed in the middle pane for the focused hierarchy node. */
function tagsForFocus(node: HierNode | null): Tag[] {
  if (!node) return [];
  if (node.level === "tag" && plottable(node.tag)) return [node.tag!];
  return tagsUnder(node);
}

function defaultTagsFor(node: HierNode | null): string[] {
  if (!node) return [];
  if (node.level === "tag" && plottable(node.tag)) return [node.tag!.id];
  const all = tagsUnder(node);
  const preferred = all.filter((t) => t.role === "PV" || t.role === "IND");
  return (preferred.length ? preferred : all).slice(0, MAX_PLOT_TAGS).map((t) => t.id);
}

function levelName(level: string): string {
  if (level === "equipment") return "Equipment";
  if (level === "component") return "Component";
  return level.charAt(0).toUpperCase() + level.slice(1);
}

export function GraphsWorkbench() {
  const router = useRouter();
  const params = useSearchParams();
  const { clock } = useSession();
  const { pin, setPin } = useHierarchyPin();
  const plant = useApi<PlantView>("/plant");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const orders = useApi<{ work_orders: WorkOrder[] }>("/work-orders");
  const roots = useMemo(() => (plant.data ? buildHierarchy(plant.data) : []), [plant.data]);

  const assetParam = params.get("asset");
  const tagIds = parseTagList(params.get("tags"));
  const showAlerts = params.get("overlays") !== "0";
  const win = parseWindow(params, clock?.now ?? null);
  const range = windowRange(win, clock?.now ?? null, clock?.sim_start ?? null);

  // Shell rail owns hierarchy; Explorer focuses on ?asset=, else global scope, else first tag/site.
  const focusId =
    assetParam ??
    pin?.id ??
    (tagIds[0] ? findNode(roots, tagIds[0])?.equipmentId ?? tagIds[0] : null) ??
    roots[0]?.id ??
    null;
  const focus = findNode(roots, focusId);
  const crumb = pathOf(roots, focus?.id ?? null);
  const middleTags = useMemo(() => tagsForFocus(focus), [focus]);

  // Deep link: asset without tags → seed plottable tags once (WO / Plant entry).
  useEffect(() => {
    if (!plant.data || tagIds.length > 0 || !assetParam) return;
    const node = findNode(roots, assetParam);
    const seeded = defaultTagsFor(node);
    if (!seeded.length) return;
    replace({ tags: seeded, win, asset: assetParam, alerts: showAlerts });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [plant.data, assetParam, roots]);

  const tagIndex = useMemo(() => {
    const map = new Map<string, { tag: Tag; equipmentId: string | null; path: HierNode[] }>();
    const walk = (n: HierNode, acc: HierNode[]) => {
      const next = [...acc, n];
      if (n.tag) map.set(n.id, { tag: n.tag, equipmentId: n.equipmentId, path: next });
      n.children.forEach((c) => walk(c, next));
    };
    roots.forEach((r) => walk(r, []));
    return map;
  }, [roots]);

  const selected = tagIds
    .map((id) => tagIndex.get(id))
    .filter((x): x is NonNullable<typeof x> => !!x);

  const equipmentIds = useMemo(() => {
    const ids = new Set<string>();
    for (const s of selected) if (s.equipmentId) ids.add(s.equipmentId);
    if (focus?.equipmentId) ids.add(focus.equipmentId);
    if (focus?.level === "equipment") ids.add(focus.id);
    return [...ids];
  }, [selected, focus]);

  const eqQuery = equipmentIds[0] ? enc(equipmentIds[0]) : null;
  const plotAlerts = useApi<{ alerts: Alert[] }>(
    eqQuery ? `/alerts?equipment_id=${eqQuery}&limit=1000` : `/alerts?limit=300`,
    [eqQuery, tagIds.join(",")],
  );

  const relatedAlerts = useMemo(() => {
    const all = plotAlerts.data?.alerts ?? [];
    if (!range) return [];
    const startMs = Date.parse(range.start);
    const endMs = Date.parse(range.end);
    const tagSet = new Set(tagIds);
    const eqSet = new Set(equipmentIds);
    return all.filter((a) => {
      if (!alertOverlaps(a.time, a.cleared_at, startMs, endMs)) return false;
      if (tagSet.size && a.tags.some((t) => tagSet.has(t.id))) return true;
      if (a.equipment && eqSet.has(a.equipment.id)) return true;
      return false;
    });
  }, [plotAlerts.data, range, tagIds, equipmentIds]);

  const overlayMarkers = showAlerts
    ? relatedAlerts
        .filter((a) => !tagIds.length || a.tags.length === 0 || a.tags.some((t) => tagIds.includes(t.id)))
        .map((a) => ({
          time: a.time,
          label: a.message,
          kind: a.kind,
          severity: a.severity,
          clearedAt: a.cleared_at,
        }))
    : [];

  const relatedCases = useMemo(() => {
    if (!focus) return [];
    return (cases.data?.cases ?? []).filter((c) => caseInScope(c, workScope(focus)));
  }, [cases.data, focus]);

  const relatedOrders = useMemo(() => {
    if (!focus) return [];
    return (orders.data?.work_orders ?? []).filter((w) => orderInScope(w, workScope(focus)));
  }, [orders.data, focus]);

  function replace(next: { tags: string[]; win: GraphsWindow; asset?: string | null; alerts?: boolean }) {
    const p = writeGraphsParams(next);
    router.replace(`/graphs?${p}`);
  }

  /** Crumb / deep-link select: sets global scope and Explorer focus; tags stay until Add to plot. */
  function selectAsset(id: string) {
    const node = findNode(roots, id);
    if (!node) return;
    setPin({ id: node.id, label: node.label });
    if (node.level === "tag") {
      replace({ tags: tagIds, win, asset: node.equipmentId ?? node.parentId ?? id, alerts: showAlerts });
      return;
    }
    replace({ tags: tagIds, win, asset: id, alerts: showAlerts });
  }

  function addToPlot(tagId: string) {
    if (tagIds.includes(tagId)) return;
    if (tagIds.length >= MAX_PLOT_TAGS) return;
    const info = tagIndex.get(tagId);
    replace({
      tags: [...tagIds, tagId],
      win,
      asset: assetParam ?? info?.equipmentId ?? focusId,
      alerts: showAlerts,
    });
  }

  function removeTag(id: string) {
    replace({ tags: tagIds.filter((t) => t !== id), win, asset: assetParam, alerts: showAlerts });
  }

  function setWin(next: GraphsWindow) {
    replace({ tags: tagIds, win: next, asset: assetParam, alerts: showAlerts });
  }

  if (!plant.data) return <Loading error={plant.error} />;

  const contextBits = [
    selected.length
      ? selected.map((s) => s.tag.tag).join(", ")
      : "no tags on plot",
    win.kind === "preset" ? `${win.hours >= 24 ? `${win.hours / 24} d` : `${win.hours} h`}` : win.kind === "all" ? "full range" : "custom",
    showAlerts ? "alert overlays on" : "overlays off",
  ];
  const atCap = tagIds.length >= MAX_PLOT_TAGS;

  return (
    <div className="graphs-page explorer-page">
      <header className="graphs-head">
        <div className="graphs-title-row">
          <h1>Explorer</h1>
          <PinnedFilterBanner />
        </div>
        <p className="lede muted">Pick an element in the hierarchy rail, add tags to the plot, and read trends with related work.</p>
      </header>

      <div className="explorer-panes explorer-panes-two">
        <div className="explorer-mid">
          <section className="graphs-context" aria-label="Plot context">
            <div className="graphs-context-line">
              <span className="graphs-context-k">Plotting</span>
              <span className="graphs-context-v">{contextBits.join(" · ")}</span>
              {focus && (
                <Link className="small" href={`/plant?asset=${enc(focus.id)}`}>
                  Open in Plant
                </Link>
              )}
              {focus && (
                <Link className="small" href={`/graph?node=${enc(focus.equipmentId ?? focus.id)}`}>
                  Knowledge graph
                </Link>
              )}
            </div>
            {crumb.length > 0 && (
              <div className="crumb graphs-crumb">
                {crumb.map((n, i) => (
                  <span key={n.id}>
                    {i > 0 && <span className="explore-sep"> / </span>}
                    <button type="button" className="link" onClick={() => selectAsset(n.id)}>
                      {n.label}
                    </button>
                  </span>
                ))}
              </div>
            )}
            <TrendWindowControls
              win={win}
              range={range}
              showAlerts={showAlerts}
              alertCount={relatedAlerts.length}
              onPreset={(hours) => setWin({ kind: "preset", hours })}
              onAll={() => setWin({ kind: "all" })}
              onCustom={(start, end) => setWin({ kind: "custom", start, end })}
              onToggleAlerts={(on) => replace({ tags: tagIds, win, asset: assetParam, alerts: on })}
            />
          </section>

          <section className="explorer-tags explorer-pane" aria-label="Tags at this level">
          <div className="explorer-pane-head">
            <span className="hier-title">Tags</span>
            {focus && (
              <div className="muted small explorer-focus-line">
                <HierIcon level={focus.level} size="sm" />
                {levelName(focus.level)} · {focus.label}
                {focus.code ? ` · ${focus.code}` : ""}
              </div>
            )}
          </div>
          {middleTags.length === 0 ? (
            <p className="muted small pad">No plottable tags under this element. Expand or pick equipment lower in the tree.</p>
          ) : (
            <table className="tags explorer-tag-table">
              <thead>
                <tr>
                  <th>Tag</th>
                  <th>Description</th>
                  <th className="num">Value</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {middleTags.map((t) => {
                  const onPlot = tagIds.includes(t.id);
                  return (
                    <tr key={t.id} className={onPlot ? "sel" : ""}>
                      <td className="mono">{t.tag}</td>
                      <td>{t.description}</td>
                      <td className={`num${t.quality ? " bad" : ""}`}>
                        {fmtNum(t.value ?? null, 4)}
                        <span className="muted"> {t.units}</span>
                      </td>
                      <td className="explorer-add-cell">
                        {onPlot ? (
                          <button type="button" className="tiny" onClick={() => removeTag(t.id)}>
                            On plot · remove
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="primary tiny"
                            disabled={atCap}
                            title={atCap ? `Maximum ${MAX_PLOT_TAGS} tags on the plot` : "Add to plot"}
                            onClick={() => addToPlot(t.id)}
                          >
                            Add to plot
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
          {atCap && <p className="muted small pad">Plot is full ({MAX_PLOT_TAGS} tags). Remove one to add another.</p>}
          </section>
        </div>

        <section className="graphs-main explorer-plots explorer-pane" aria-label="Plots">
          <div className="explorer-pane-head">
            <span className="hier-title">Plots</span>
          </div>
          <div className="graphs-chips" aria-label="Selected tags">
            {selected.length === 0 && <span className="muted small">No tags on the plot yet — use Add to plot.</span>}
            {selected.map((s) => (
              <button key={s.tag.id} type="button" className="graphs-chip" onClick={() => removeTag(s.tag.id)} title="Remove from plot">
                <span className="mono">{s.tag.tag}</span>
                <span className="muted">{s.tag.units}</span>
                <span aria-hidden>×</span>
              </button>
            ))}
          </div>

          {!range && <div className="muted pad">Waiting for plant clock…</div>}
          {range && selected.length === 0 && (
            <div className="empty graphs-empty">Select a level on the left, then Add to plot.</div>
          )}
          {range &&
            selected.map((s) => (
              <article key={s.tag.id} className="graphs-plot">
                <div className="graphs-plot-meta">
                  <strong className="mono">{s.tag.tag}</strong>
                  <span>{s.tag.description}</span>
                  <span className="muted">
                    {fmtNum(s.tag.value ?? null, 4)} {s.tag.units}
                    {s.tag.time ? ` · ${fmtTime(s.tag.time)}` : ""}
                  </span>
                  {s.equipmentId && (
                    <Link className="small" href={`/plant?asset=${enc(s.equipmentId)}`}>
                      Equipment
                    </Link>
                  )}
                </div>
                <Trend tagId={s.tag.id} start={range.start} end={range.end} markers={overlayMarkers} height={180} />
              </article>
            ))}

          <div className="graphs-related">
            <section>
              <h2>Related alerts</h2>
              {relatedAlerts.length === 0 && <p className="muted small">No overlapping alerts for this selection.</p>}
              {relatedAlerts.slice(0, 6).map((a) => (
                <AlertRow key={a.id} a={a} compact />
              ))}
              {relatedAlerts.length > 0 && (
                <p className="small">
                  <Link href="/alerts">All alerts</Link>
                </p>
              )}
            </section>
            <section>
              <h2>Cases</h2>
              {relatedCases.length === 0 && <p className="muted small">No open cases on this focus.</p>}
              <ul className="graphs-rel-list">
                {relatedCases.map((c) => (
                  <li key={c.id}>
                    <Link href={`/cases/${enc(c.id)}`}>{c.title}</Link> <StatusBadge status={c.status} />
                  </li>
                ))}
              </ul>
            </section>
            <section>
              <h2>Work orders</h2>
              {relatedOrders.length === 0 && <p className="muted small">No open work orders on this focus.</p>}
              <ul className="graphs-rel-list">
                {relatedOrders.map((w) => (
                  <li key={w.id}>
                    <Link href="/work-orders">{w.title}</Link> <StatusBadge status={w.status} />
                  </li>
                ))}
              </ul>
            </section>
          </div>
        </section>
      </div>
    </div>
  );
}
