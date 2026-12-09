"""The tool registry: every agent tool by name, with its input schema (from `spec.py`) and implementation. Builds the
SDK tool objects for one agent run, bound to the session's context. Each call is logged; tool errors go back to
the model as error results so it can correct itself."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable

from anthropic import beta_tool
from anthropic.lib.tools import ToolError as SdkToolError
from pydantic import BaseModel, ValidationError

from agents.tools import core
from agents.tools import spec as s


@dataclass(frozen=True)
class ToolDef:
    input: type[BaseModel]
    fn: Callable[..., BaseModel]
    description: str
    writes: bool = False      # write tools get the agent's name and who asked


TOOLS: dict[str, ToolDef] = {
    "get_subgraph": ToolDef(s.SubgraphInput, core.get_subgraph,
        "Neighbourhood of a node in the plant knowledge graph: nodes with their properties, and edges. Start from "
        "plant:<PLANT>, unit:<PLANT>:<UNIT>, eq:<PLANT>:<EQUIPMENT>, an alert, case, work order or document id."),
    "find_alerts": ToolDef(s.FindAlertsInput, core.find_alerts,
        "Alerts up to the plant clock, newest first: fired tags, suggested failure modes, case, category, and "
        "explanation with explained_by (the operator change or upstream alert that explains it)."),
    "get_tag_history": ToolDef(s.TagHistoryInput, core.get_tag_history,
        "Trend of one tag up to the plant clock: mean of good values per interval, with first, last, min, max."),
    "search_documents": ToolDef(s.SearchDocumentsInput, core.search_documents,
        "Search manuals, procedures, drawings, business data and records. Returns chunks with document id, "
        "revision, status (current or superseded), section and the nodes they describe."),
    "get_procedure": ToolDef(s.GetProcedureInput, core.get_procedure,
        "The operating procedure sections for a task, whole and in order, from current procedures."),
    "find_work_orders": ToolDef(s.FindWorkOrdersInput, core.find_work_orders,
        "Work orders (maintenance history) by equipment, case or status: what was done, what was found, cost, "
        "parts used."),
    "find_shift_logs": ToolDef(s.FindShiftLogsInput, core.find_shift_logs,
        "Shift log and handover entries up to the plant clock, newest first."),
    "find_proposals": ToolDef(s.FindProposalsInput, core.find_proposals,
        "Proposals (work orders, setpoint and schedule changes) and their status: pending, approved, rejected, "
        "expired, applied."),
    "open_case": ToolDef(s.OpenCaseInput, core.open_case,
        "Open an investigation case on equipment, with the suspected failure modes and the alerts that are its "
        "evidence. Needs no approval. Only for a fault no existing case covers.", writes=True),
    "propose_work_order": ToolDef(s.ProposeWorkOrderInput, core.propose_work_order,
        "Propose a work order for human approval, with the reason, priority and estimated cost.", writes=True),
    "propose_setpoint_change": ToolDef(s.ProposeSetpointChangeInput, core.propose_setpoint_change,
        "Propose a setpoint, mode (0 manual, 1 auto) or output change for human approval. Cascade-driven setpoints "
        "and tags written by a controller are refused; an output can only be moved in manual mode. In a live plant "
        "an approved change is applied at the next scan (status applied) or refused by the plant with a reason; "
        "with recorded data it is logged only.", writes=True),
    "propose_schedule_change": ToolDef(s.ProposeScheduleChangeInput, core.propose_schedule_change,
        "Propose a schedule change (production plan, maintenance timing) for human approval.", writes=True),
}


def build(names: tuple[str, ...], ctx: core.ToolContext, log: list[dict[str, Any]], agent: str,
          requested_by: str | None = None) -> list:
    """SDK tool objects for `names`, in that order (a fixed order keeps the cached prefix stable)."""
    def make(name: str, d: ToolDef):
        def call(**kw: Any) -> str:
            entry: dict[str, Any] = {"tool": name, "input": kw}
            log.append(entry)
            try:
                inp = d.input.model_validate(kw)
                extra: dict[str, Any] = {"agent": agent} if d.writes else {}
                if name.startswith("propose_"):
                    extra["requested_by"] = requested_by
                result = d.fn(ctx, inp, **extra)
            except (core.ToolError, ValidationError, ValueError) as e:
                entry["error"] = str(e)
                raise SdkToolError(json.dumps({"error": str(e)})) from e
            if d.writes:
                entry["result"] = result.model_dump(mode="json")
            return result.model_dump_json(exclude_none=True)
        return beta_tool(call, name=name, description=d.description, input_schema=d.input)

    return [make(n, TOOLS[n]) for n in names]
