// Resolve what a proposal touches: equipment, tag, plant — from payload, case, or plant hierarchy.
import { resolveFocus, plantCodeOf } from "./attention";
import type { CaseSummary, PlantView, Proposal } from "./types";

export const PROPOSAL_KINDS = ["work_order", "setpoint_change", "schedule_change"] as const;
export type ProposalKind = (typeof PROPOSAL_KINDS)[number];

export const PROPOSAL_KIND_LABEL: Record<string, string> = {
  work_order: "Work order",
  setpoint_change: "Setpoint",
  schedule_change: "Schedule",
};

export type ProposalTarget = {
  equipmentId: string | null;
  tagId: string | null;
  plant: string | null;
  rawId: string | null;
};

export function proposalTarget(
  p: Proposal,
  plants: PlantView["plants"],
  cases: CaseSummary[] = [],
): ProposalTarget {
  const payload = p.payload ?? {};
  const raw =
    (typeof payload.equipment_id === "string" && payload.equipment_id) ||
    (typeof payload.tag_id === "string" && payload.tag_id) ||
    null;
  let equipmentId: string | null = null;
  let tagId: string | null = null;
  if (raw) {
    const hit = resolveFocus(plants, raw);
    equipmentId = hit?.equipmentId ?? null;
    tagId = hit?.tagId ?? (typeof payload.tag_id === "string" ? payload.tag_id : null);
  }
  if (!equipmentId && p.case_id) {
    const c = cases.find((x) => x.id === p.case_id);
    equipmentId = c?.equipment[0]?.id ?? null;
  }
  if (!equipmentId && typeof payload.equipment_id === "string") equipmentId = payload.equipment_id;
  const plant = plantCodeOf(equipmentId ?? tagId ?? raw) ?? p.plant ?? null;
  return { equipmentId, tagId, plant, rawId: raw };
}

export function kindLabel(kind: string): string {
  return PROPOSAL_KIND_LABEL[kind] ?? kind.replace(/_/g, " ");
}
