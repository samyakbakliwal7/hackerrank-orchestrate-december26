"""The agent loop (LangGraph): prepare -> agent <-> tools -> gate -> (retry -> agent) | finalize.

LangGraph owns the control flow; each model turn goes through the google-genai SDK (llm.chat) so tokens are
exact and every turn is cached. The model can only read (13 tools) and submit (submit_plan); the gate decides.
Caps: MAX_STEPS model turns, MAX_TOOL_CALLS tool calls, MAX_REJECTIONS gate rejections, output tokens per turn.
Every case writes a trace (model turns, tool calls, gate results, tokens, outcome).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TypedDict

from google.genai import types
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph

from . import models as M
from .data import Dataset
from .engine import plan_case
from .gate import MAX_REJECTIONS, Gate, PlanSubmission
from .hidden_rules import HiddenRules, to_constraints
from .llm import LLM
from .media import MediaReader
from .paths import CODE_DIR, PACKAGE_DIR
from .tools import CaseTools
from .usage_ledger import call_cost_usd

SYSTEM_PROMPT = (PACKAGE_DIR / "prompts" / "agent_system.md").read_text(encoding="utf-8")
TRACE_DIR = CODE_DIR / "evaluation" / "traces"
MAX_STEPS = 10            # model turns per case, retries included
MAX_TOOL_CALLS = 24       # read-only tool calls per case
MAX_RESULT_CHARS = 14000  # a tool result longer than this is truncated for the model
NUDGE = "Call the tools you still need, then call submit_plan with your complete plan."
HARD_ASKS = M.HARD_CASE_TYPES  # A/B review, test proposal, peer, creative/placement fit


# ---------------------------------------------------------------- tool declarations

def _inline(schema: dict[str, Any]) -> dict[str, Any]:
    """Inline $defs/$ref and drop titles so the schema is self-contained for function calling."""
    defs = schema.get("$defs", {})

    def walk(node: Any) -> Any:
        if isinstance(node, dict):
            if "$ref" in node:
                return walk(defs[node["$ref"].split("/")[-1]])
            return {k: walk(v) for k, v in node.items() if k not in ("$defs", "title")}
        if isinstance(node, list):
            return [walk(x) for x in node]
        return node
    return walk(schema)


def _decl(name: str, description: str, properties: dict[str, Any] | None = None,
          required: list[str] | None = None) -> types.FunctionDeclaration:
    params: dict[str, Any] = {"type": "object", "properties": properties or {}}
    if required:
        params["required"] = required
    return types.FunctionDeclaration(name=name, description=description, parameters_json_schema=params)


S, I, N = {"type": "string"}, {"type": "integer"}, {"type": "number"}
TOOLS = [types.Tool(function_declarations=[
    _decl("get_case", "The request, its hidden rules (asks_for, limits, prices) and the campaign brief."),
    _decl("list_scopes", "All scopes of the case: market, audience, platform, language, eligibility, spend cap."),
    _decl("get_option_metrics", "Engine metrics for every ad in every scope: spend, outcomes, primary and "
          "secondary values with status, extra checks, projections, fundable/blockers, ad limit, source IDs.",
          {"scope_id": S}),
    _decl("get_reports", "Outcome and secondary report rows of one delivery visible at the cutoff, with trust "
          "labels and which rows the engine used.", {"delivery_id": S}, ["delivery_id"]),
    _decl("get_ad_limits", "Ad limits visible at the cutoff, which one is in force, and facts read from the note.",
          {"ad_id": S, "scope_id": S}),
    _decl("list_ab_tests", "Completed A/B comparisons of this case visible at the cutoff, with arms and deliveries."),
    _decl("get_ab_test", "One completed comparison: per arm the deliveries (pooled if several), assignment, what "
          "changed, what was held fixed, primary and secondary results, ad copy/CTA/media, and which fields are "
          "identical across arms.", {"comparison_id": S}, ["comparison_id"]),
    _decl("get_video_segments", "Video segments of one delivery: window (from the original video's start), "
          "playbacks, retention, CTA clicks and CTA clicks per 100 playbacks.", {"delivery_id": S}, ["delivery_id"]),
    _decl("inspect_creative", "Copy, CTA and a description of the image or video of an ad (this case or a peer). "
          "For a video pass start_ms and end_ms of a segment to see that window.",
          {"ad_id": S, "start_ms": I, "end_ms": I}, ["ad_id"]),
    _decl("get_peer_benchmarks", "Peer ads of this campaign with their deliveries and visible reports."),
    _decl("fill_budget", "Code counts the dollars for YOUR decision. order = option_ids (from get_option_metrics) "
          "in the order you decided to fund them; code applies budget, scope caps, ad limits, whole dollars, max "
          "bookings and whole blocks in that order and returns the allocations and what was not funded and why. "
          "If the question defines a booking menu, pass menu_items (item names) instead; code checks and prices them.",
          {"order": {"type": "array", "items": S}, "menu_items": {"type": "array", "items": S}}),
    _decl("calc", "Exact arithmetic. op: rate(a=num,b=den) | rate_change(a=num,b=den,c=delta_num,d=delta_den) | "
          "pp_gap(a=rate_pct,b=limit_pct) | per_100(a=count,b=base) | cost_per_outcome(a=spend,b=outcomes) | "
          "net_value(a=outcomes,b=unit_value,c=incentive,d=spend) | max_count_within_limit(a=denominator) | "
          "projected_outcomes(a=budget,b=historical_spend,c=historical_outcomes).",
          {"op": {"type": "string", "enum": ["rate", "rate_change", "pp_gap", "per_100", "cost_per_outcome",
                                             "net_value", "max_count_within_limit", "projected_outcomes"]},
           "a": N, "b": N, "c": N, "d": N}, ["op"]),
    _decl("estimate_test", "Cost of a proposed test (arms x media + fees) against the budget left after the "
          "recommended rollout, and whether it can report by the stated date. Defaults come from the request.",
          {"media_per_arm_usd": N, "arm_count": I, "one_time_fees_usd": N, "result_needed_by": S}),
    types.FunctionDeclaration(name="submit_plan", description="Submit the complete plan once. Code checks it; "
                              "if problems come back, fix them and submit again. Each evidence ref cites exactly one "
                              "record ID you retrieved with a tool in this case, in source_id; cite several records as "
                              "several refs. Never cite an option_id such as ad_73@scope_114 (only for fill_budget). "
                              "Example: {\"source_id\": \"outcome-report_92\", \"detail\": \"17 qualifying "
                              "orders on $67 spend\"}.",
                              parameters_json_schema=_inline(PlanSubmission.model_json_schema())),
])]


# ---------------------------------------------------------------- per-case runtime

@dataclass
class CaseRun:
    case_id: str
    tools: CaseTools
    gate: Gate
    llm: LLM
    model: str
    effort: str
    route_reason: str
    events: list[dict[str, Any]] = field(default_factory=list)
    usage: dict[str, int] = field(default_factory=lambda: {"input": 0, "cached_input": 0, "output": 0,
                                                            "thinking": 0, "calls": 0, "cache_hits": 0})
    usage_by_model: dict[str, dict[str, int]] = field(default_factory=dict)
    escalation: tuple[str, str] | None = None     # (model, effort) for one rerun after repeated rejections
    escalated: bool = False
    attempts: list[dict[str, Any]] = field(default_factory=list)  # finished attempts before an escalation
    restart: Any = None                           # builds (first message, fresh gate) for the escalated rerun


class AgentState(TypedDict, total=False):
    case_id: str
    contents: list[types.Content]
    steps: int
    tool_calls: int
    pending_calls: list[types.FunctionCall]
    response_parts: list[types.Part]
    submit_call: types.FunctionCall | None
    outcome: str | None
    stop_reason: str | None
    escalate: bool
    escalate_reason: str | None


def route(form: HiddenRules | None, setup: str) -> tuple[str, str, str]:
    """(model, effort, route) for a case: the hard route for A/B review, test proposal, peer or creative/
    placement fit questions, the easy route otherwise. Models come from models.SETUPS[setup]."""
    asks = set(form.asks_for) if form else set()
    hits = sorted(asks & HARD_ASKS)
    model, effort = M.SETUPS[setup]["hard" if hits else "easy"]
    return model, effort, ("hard: " + ", ".join(hits)) if hits else "easy"


def _run(config: RunnableConfig) -> CaseRun:
    return config["configurable"]["run"]


def _compact(result: dict[str, Any]) -> dict[str, Any]:
    text = json.dumps(result, ensure_ascii=False, separators=(",", ":"), default=str)
    if len(text) <= MAX_RESULT_CHARS:
        return json.loads(text)
    return {"truncated": True, "json_prefix": text[:MAX_RESULT_CHARS]}


def _response(fc: types.FunctionCall, payload: dict[str, Any]) -> types.Part:
    return types.Part.from_function_response(name=fc.name, response={"result": payload}, id=fc.id)


# ---------------------------------------------------------------- graph nodes

def node_agent(state: AgentState, config: RunnableConfig) -> AgentState:
    run = _run(config)
    if state["steps"] >= MAX_STEPS:
        if run.escalation is not None and not run.escalated:   # out of turns on the cheap model: escalate
            return {"escalate": True, "escalate_reason": f"reached the {MAX_STEPS}-turn cap on {run.model}"}
        return {"stop_reason": "step_cap"}
    content, usage, hit = run.llm.chat(model=run.model, effort=run.effort, system=SYSTEM_PROMPT,
                                       contents=state["contents"], tools=TOOLS, purpose="agent", case_id=run.case_id)
    per_model = run.usage_by_model.setdefault(run.model, {"input": 0, "cached_input": 0, "output": 0, "thinking": 0})
    for k in ("input", "cached_input", "output", "thinking"):
        run.usage[k] += usage.get(k, 0)
        per_model[k] += usage.get(k, 0)
    run.usage["cache_hits" if hit else "calls"] += 1
    parts = content.parts or []
    calls = [p.function_call for p in parts if p.function_call]
    text = " ".join(p.text for p in parts if p.text and not p.thought).strip()
    run.events.append({"type": "model", "step": state["steps"] + 1, "model": run.model, "cache_hit": hit,
                       "usage": usage, "text": text[:1500],
                       "function_calls": [{"name": c.name, "args": dict(c.args or {})} for c in calls]})
    contents = [*state["contents"], content]
    if not calls:
        contents.append(types.Content(role="user", parts=[types.Part(text=NUDGE)]))
    return {"contents": contents, "steps": state["steps"] + 1, "pending_calls": calls}


def node_tools(state: AgentState, config: RunnableConfig) -> AgentState:
    run = _run(config)
    parts: list[types.Part] = []
    submit = None
    used = state["tool_calls"]
    for fc in state["pending_calls"]:
        if fc.name == "submit_plan":
            submit = fc
            continue
        args = dict(fc.args or {})
        if used >= MAX_TOOL_CALLS:
            result: dict[str, Any] = {"error": "tool-call budget used up; call submit_plan now"}
        else:
            result = run.tools.call(fc.name, args)
            used += 1
        run.events.append({"type": "tool", "name": fc.name, "args": args, "ok": "error" not in result,
                           "result_preview": json.dumps(result, ensure_ascii=False, default=str)[:1200]})
        parts.append(_response(fc, _compact(result)))
    if submit is not None:
        return {"tool_calls": used, "response_parts": parts, "submit_call": submit}
    return {"tool_calls": used, "contents": [*state["contents"], types.Content(role="user", parts=parts)],
            "response_parts": [], "submit_call": None}


def node_gate(state: AgentState, config: RunnableConfig) -> AgentState:
    run = _run(config)
    fc = state["submit_call"]
    payload = dict(fc.args or {})
    res = run.gate.submit(payload)
    run.events.append({"type": "gate", "attempt": len(run.gate.history), "accepted": res["accepted"],
                       "problems": res["problems"], "submission": payload})
    msg = res if res["accepted"] else {**res, "instruction": "Fix exactly these problems and call submit_plan again."}
    parts = [*state.get("response_parts", []), _response(fc, msg)]
    outcome = "accepted" if res["accepted"] else ("fallback" if run.gate.rejections > MAX_REJECTIONS else None)
    escalate = (not res["accepted"] and run.escalation is not None and not run.escalated
                and run.gate.rejections >= M.ESCALATE_AFTER_REJECTIONS)
    return {"contents": [*state["contents"], types.Content(role="user", parts=parts)],
            "outcome": None if escalate else outcome, "escalate": escalate,
            "escalate_reason": f"rejected {M.ESCALATE_AFTER_REJECTIONS} times by the gate on {run.model}" if escalate
            else None, "submit_call": None, "response_parts": []}


def node_escalate(state: AgentState, config: RunnableConfig) -> AgentState:
    """Rejected twice on the cheap model: rerun the case once, from a fresh conversation and gate, on the
    escalation model. The first attempt stays in the trace."""
    run = _run(config)
    run.attempts.append({"model": run.model, "effort": run.effort, "steps": state["steps"],
                         "tool_calls": state["tool_calls"], "gate": run.gate.history})
    previous = run.model
    run.model, run.effort = run.escalation
    run.escalated = True
    first, run.gate = run.restart(run.model, run.effort)
    run.events.append({"type": "escalate", "from": previous, "to": run.model, "effort": run.effort,
                       "reason": state.get("escalate_reason") or "escalated"})
    return {"contents": [first], "steps": 0, "tool_calls": 0, "pending_calls": [], "response_parts": [],
            "submit_call": None, "outcome": None, "escalate": False, "escalate_reason": None}


def node_finalize(state: AgentState, config: RunnableConfig) -> AgentState:
    _, outcome = _run(config).gate.final_row()
    return {"outcome": outcome}


def after_agent(state: AgentState) -> str:
    if state.get("escalate"):
        return "escalate"
    if state.get("stop_reason"):
        return "finalize"
    return "tools" if state.get("pending_calls") else "agent"


def after_tools(state: AgentState) -> str:
    return "gate" if state.get("submit_call") is not None else "agent"


def after_gate(state: AgentState) -> str:
    if state.get("escalate"):
        return "escalate"
    return "finalize" if state.get("outcome") else "agent"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("agent", node_agent)
    g.add_node("tools", node_tools)
    g.add_node("gate", node_gate)
    g.add_node("escalate", node_escalate)
    g.add_node("finalize", node_finalize)
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", after_agent, ["tools", "agent", "escalate", "finalize"])
    g.add_conditional_edges("tools", after_tools, ["gate", "agent"])
    g.add_conditional_edges("gate", after_gate, ["agent", "escalate", "finalize"])
    g.add_edge("escalate", "agent")
    g.add_edge("finalize", END)
    return g.compile()


GRAPH = build_graph()


# ---------------------------------------------------------------- run one case

def first_message(tools: CaseTools, form: HiddenRules | None) -> types.Content:
    r = tools.req
    rules = {k: v for k, v in (form.model_dump(mode="json") if form else {}).items()
             if k not in ("supporting_quotes", "asks_for") and v not in (None, [], False, "latest")}
    brief = {"case_id": r.case_id, "question": r.question, "as_of": r.as_of.isoformat(),
             "decision_deadline": r.decision_deadline.isoformat(), "budget_usd": r.budget_usd,
             "objective": r.objective, "success_event": r.success_event,
             "secondary": f"{r.secondary_metric} {r.secondary_operator} {r.secondary_limit_pct:g}%",
             "asks_for": form.asks_for if form else ["allocation"], "hidden_rules": rules}
    return types.Content(role="user", parts=[types.Part(text="Plan this request. Investigate with the tools, then "
                                                             "call submit_plan once.\n"
                                                             + json.dumps(brief, ensure_ascii=False))])


def run_case(ds: Dataset, case_id: str, rules: dict[str, HiddenRules], llm: LLM, use_media: bool,
             setup: str, trace_dir: Path = TRACE_DIR) -> tuple[dict[str, str], dict[str, Any]]:
    """Run the agent on one case. Never raises: on any error the engine row is used and the trace says why.
    Creative descriptions use the same model and effort as the case's agent route."""
    t0 = time.time()
    form = rules.get(case_id)
    req = ds.requests[case_id]
    plan = plan_case(ds, case_id, to_constraints(form, req.as_of))
    model, effort, reason = route(form, setup)
    media = MediaReader(llm, data_dir=ds.data_dir, model=model, effort=effort) if use_media else None
    tools = CaseTools(ds, plan, form, media)
    gate = Gate(ds, plan, tools, form)
    run = CaseRun(case_id, tools, gate, llm, model, effort, reason, escalation=M.SETUPS[setup].get("escalate"))

    def restart(new_model: str, new_effort: str) -> tuple[types.Content, Gate]:
        tools.media = MediaReader(llm, data_dir=ds.data_dir, model=new_model, effort=new_effort) if use_media else None
        tools.last_estimate = None
        return first_message(tools, form), Gate(ds, plan, tools, form)
    run.restart = restart
    state: AgentState = {"case_id": case_id, "contents": [first_message(tools, form)], "steps": 0,
                         "tool_calls": 0, "pending_calls": [], "response_parts": [], "submit_call": None,
                         "outcome": None, "stop_reason": None, "escalate": False, "escalate_reason": None}
    error = None
    try:
        state = GRAPH.invoke(state, config={"configurable": {"run": run}, "recursion_limit": 4 * MAX_STEPS + 10})
    except Exception as e:  # one bad case never stops the run
        error = f"{type(e).__name__}: {e}"[:500]
    row, outcome = run.gate.final_row()
    cost = sum(call_cost_usd(m, u["input"], u["output"], u["thinking"], u["cached_input"]) or 0
               for m, u in run.usage_by_model.items())
    first_history = run.attempts[0]["gate"] if run.attempts else run.gate.history
    trace = {"case_id": case_id, "setup": setup, "model": model, "effort": effort, "route": reason,
             "escalated": run.escalated, "final_model": run.model, "attempts": run.attempts,
             "usage_by_model": run.usage_by_model, "outcome": outcome,
             "stop_reason": error and "error" or state.get("stop_reason") or ("gate" if outcome == "accepted"
                                                                              else "gate_rejections"),
             "error": error, "steps": state.get("steps", 0), "tool_calls": state.get("tool_calls", 0),
             "gate_attempts": len(run.gate.history),
             "first_try_accepted": bool(first_history and first_history[0]["accepted"]),
             "usage": run.usage, "cost_usd": round(cost or 0, 5), "seconds": round(time.time() - t0, 1),
             "hidden_rules": form.model_dump(mode="json") if form else None,
             "events": run.events, "row": row}
    trace_dir.mkdir(parents=True, exist_ok=True)
    (trace_dir / f"{case_id}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=1, default=str),
                                               encoding="utf-8")
    return row, trace
