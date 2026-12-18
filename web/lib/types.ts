// Shapes returned by the agent API (agents/read.py).
import type { AlertKind } from "./format";

export type Brief = { id: string; type: string; label: string; plant: string | null; time: string | null };

export type Tag = {
  id: string; tag: string; description: string; units: string; role: string; series_key: string;
  range_lo: number | null; range_hi: number | null; value?: number | null; quality?: number | null; time?: string | null;
};

export type Equipment = {
  id: string; label: string; equipment_class: string; criticality: string;
  components: { id: string; label: string; tags?: Tag[] }[]; tags: Tag[];
  alerts: { id: string; kind: AlertKind; severity: string; message: string }[];
  status: AlertKind | "ok";
};

export type SiteView = { id: string; label: string; location: string | null; plant_ids: string[] };

export type PlantView = {
  plant_time: string;
  sites?: SiteView[];
  plants: { id: string; code: string; label: string; units: { id: string; label: string; equipment: Equipment[] }[] }[];
};

export type Explainer = {
  id: string; type: string; label: string; plant: string | null; kind: string | null; event_time: string | null;
  lag_minutes: number | null; previous: number | null; value: number | null;
};

export type Alert = {
  id: string; time: string; severity: string; message: string; detector: string; category: string;
  explanation: string | null; kind: AlertKind; cleared_at: string | null; active: boolean; confidence: number;
  source?: string; actor?: string; method?: string | null;
  plant: string | null; equipment: { id: string; label: string } | null;
  tags: { id: string; direction: string | null }[];
  suggested_failure_modes: { id: string; label: string; confidence: number | null }[];
  case_id: string | null; explained_by: Explainer[];
};

/** One history row on alert/case/work-order detail. */
export type TimelineEvent = {
  time: string | null;
  kind: string;
  id: string;
  text: string;
  source?: string;
  actor?: string;
  method?: string | null;
  detector?: string | null;
  end_time?: string | null;
};

export type AnalyticsDetector = {
  plant: string;
  detector: string;
  section: string;
  help: string | null;
  pack: string;
  pack_path: string;
  fields: Record<string, string | number | boolean | null>;
  overrides: string[];
};

export type RemainingLife = {
  tag_id: string; limit: number; estimated_at: string; reaches_limit_at: string | null; hours_left: number | null;
  rate_per_day: number; method: string;
};

export type CaseSummary = {
  id: string; title: string; status: string; summary: string | null; opened_at: string; closed_at: string | null;
  confidence: number; source: string; actor?: string; plant: string | null; equipment: { id: string; label: string }[];
  suspected_failure_modes: { id: string; label: string; confidence: number | null }[];
  remaining_life: RemainingLife | null; evidence_count: number;
};

export type CaseDetail = CaseSummary & {
  plant_time: string; evidence: Alert[];
  work_orders: (Brief & { status: string })[]; proposals: (Brief & { status: string; kind: string })[];
  timeline: TimelineEvent[];
};

export type Proposal = Brief & {
  kind: string; title: string; reason: string; status: string; payload: Record<string, unknown>;
  estimated_cost: number | null; requested_by: string | null; decided_by: string | null; decided_at: string | null;
  expires_at: string | null; applied_at: string | null; confidence: number; case_id: string | null;
  work_order_id: string | null;
  source?: string; actor?: string;
  attributes?: { log?: string; plant?: string; plant_reason?: string };
};

/** Roster entry from GET /api/agents (not session-scoped). */
export type AgentInfo = {
  name: string;
  title: string;
  covers: string;
  effort: string;
  can_propose: boolean;
  can_open_case: boolean;
  plant_worker: boolean;
  tools: string[];
};

export type WorkOrder = Brief & {
  title: string; status: string; priority: string; description: string | null; finding: string | null;
  cost: number | null; closed_at: string | null; targets: Brief[]; case_id: string | null; source: string;
  actor?: string;
};

export type UsageBucket = {
  usd: number; calls: number;
  input_tokens: number; output_tokens: number;
  cache_read_input_tokens: number; cache_creation_input_tokens: number;
};

export type UsageReport = {
  days: number; since: string;
  caps: {
    chat_usd: number; chat_spent_usd: number; chat_remaining_usd: number;
    plant_usd: number; plant_spent_usd: number; plant_remaining_usd: number;
  };
  total: UsageBucket;
  by_day: (UsageBucket & { day: string })[];
  by_agent: (UsageBucket & { agent: string })[];
  by_kind: Record<string, UsageBucket>;
  recent: {
    time: string; job: string; model: string; usd: number; note: string; agent: string | null;
    session_id: string | null; input_tokens: number; output_tokens: number;
    cache_read_input_tokens: number; cache_creation_input_tokens: number;
  }[];
};

export type Kpi = {
  id: string; plant: string; name: string; description: string | null; category: string; units: string;
  better: "higher" | "lower"; target: number | null; value: number | null; series: [string, number][];
};

export type DocSummary = Brief & {
  doc_type: string; title: string; revision: string | null; status: string; doc_date: string | null;
  author: string | null; describes: Brief[];
};

export type DocDetail = DocSummary & {
  uri: string | null; supersedes: Brief[]; superseded_by: Brief[];
  chunks: { seq: number; section: string; text: string; node_ids: string[] }[];
};

export type DocHit = {
  doc_id: string; title: string; doc_type: string; revision: string | null; status: string; section: string;
  text: string; node_ids: string[]; score: number;
};

export type TrendData = {
  tag_id: string; description: string; units: string; plant_time: string; points: [string, number][];
  first: number | null; last: number | null; minimum: number | null; maximum: number | null; baseline_hint: string;
};
