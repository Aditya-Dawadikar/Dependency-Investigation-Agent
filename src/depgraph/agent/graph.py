"""The LangGraph state machine: rules gather facts, and the model only explains them."""

import json
import re
import time
import uuid
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any

from langgraph.graph import END, StateGraph

from depgraph.agent.cards import build_cards
from depgraph.agent.context import build_compose_context, build_converse_context, build_repair_context
from depgraph.agent.debug import DebugLog, debug_path
from depgraph.agent.events import RunLog, invoke_logged, usage_of
from depgraph.agent.executor import gaps, merge_results, run_plan
from depgraph.agent.gate import DECLINED, ApprovalRequired, GatedRunner, PendingApproval, ScanGate
from depgraph.agent.intent import route_with_llm
from depgraph.agent.llm import parse_draft
from depgraph.agent.models import AgentState, ExplanationDraft, Issue, Route
from depgraph.agent.planner import plan_with_llm
from depgraph.agent.plans import run_plan as run_fixed_plan
from depgraph.agent.react import react
from depgraph.agent.render import (
    render_answer,
    render_evidence,
    render_facts,
    render_limits,
    template_explanation,
)
from depgraph.agent.results import ToolRunner
from depgraph.agent.router import SUPPORTED, guard_question, route_question
from depgraph.agent.scope import (
    ConversationContext,
    PlanSpec,
    Refusal,
    answered_by,
    check_interpretation,
    check_steps,
    compile_steps,
    compose_question,
    describe_interpretation,
    interpret_with_model,
    interpret_with_rules,
)
from depgraph.agent.variants import SCOPED_VARIANTS, graph_rag_retrieve, rewrite_query
from depgraph.agent.verify import banned_claims, verify_draft
from depgraph.config import Settings
from depgraph.tools.investigation import InvestigationTools
from depgraph.tools.schemas import Evidence, ToolResult

_FACT_LIKE = re.compile(r"\d|\bGHSA\b|\bCVE\b|node_modules/", re.IGNORECASE)


def _registry(state: AgentState) -> dict[str, Evidence]:
    items = [item for result in state["results"] for item in result.evidence]
    items += [card.evidence for card in state["cards"]]
    return {item.id: item for item in items}


def _dev_paths(results: list[ToolResult]) -> set[str]:
    paths = set()
    for result in results:
        if result.tool == "get_production_exposure":
            paths |= {row["install_path"] for row in result.data if row["exposure"] == "dev_only"}
        elif result.tool == "find_findings":
            paths |= {row["install_path"] for row in result.data if row["dev_only"]}
    return paths


def has_investigation_facts(text: str) -> bool:
    """Return True if small talk states something that only evidence can support."""
    return bool(_FACT_LIKE.search(text)) or bool(banned_claims(text))


def advisory_details(results: list[ToolResult]) -> str:
    return " ".join(str(result.data.get("details")) for result in results if result.tool == "get_advisory")


class Agent:
    """Builds and runs the graph for one set of tools and one optional model."""

    def __init__(
        self,
        tools: InvestigationTools,
        settings: Settings,
        llm: Any | None = None,
        trace_path: Path | None = None,
    ):
        self._tools = tools
        self._settings = settings
        self._llm = llm
        self._trace_path = trace_path
        self._graph = self._build()

    @property
    def scoped(self) -> bool:
        """True for plan_execute and react, which take the conversation context and approvals."""
        return self._settings.agent_variant in SCOPED_VARIANTS

    @property
    def interprets_context(self) -> bool:
        """True if a model interprets the conversation, so the chat may pass on references it cannot resolve."""
        return self.scoped and self._llm is not None

    def ask(
        self,
        question: str,
        overrides: dict[str, str] | None = None,
        followup: str | None = None,
        context: ConversationContext | None = None,
        approval: PendingApproval | None = None,
    ) -> AgentState:
        """Answer one question and return the final state.

        A followup is shown to the model with the fresh evidence, and its reply is verified as usual.
        The scoped agents also read the conversation context. An approval resumes a question
        that stopped at the gate, with the same interpretation and no budget.
        """
        started = time.monotonic()
        debug = DebugLog(debug_path(question, self._settings.agent_variant)) if self._settings.debug else None
        log = RunLog(echo=debug)
        try:
            log.add("question", "start", question=question, overrides=overrides, agent_variant=self._settings.agent_variant,
                    approved=approval is not None)
            state = self._graph.invoke(
                {
                    "question": question, "overrides": overrides, "followup": followup, "warnings": [],
                    "results": [], "failures": [], "log": log, "context": context, "approval": approval,
                }
            )
            if debug is not None:
                log.show("final_answer", "finalize", answer=state.get("answer"))
                state["debug_log"] = str(debug.path)
        finally:
            if debug is not None:
                debug.close()
        self._write_trace(state, time.monotonic() - started)
        return state

    def decline(self, pending: PendingApproval) -> AgentState:
        """Record that the user declined a large read. Nothing is retrieved."""
        log = RunLog()
        log.add("question", "start", question=pending.question, agent_variant=self._settings.agent_variant)
        log.add("decision", "gate", decision="declined", rows=pending.rows, calls=pending.calls)
        log.add("answer", "finalize", answer_mode="declined")
        return {"question": pending.question, "answer": DECLINED, "answer_mode": "declined", "log": log,
                "results": [], "warnings": [], "route": Route("free_form")}

    def converse(self, text: str, recent: list[tuple[str, str]]) -> str | None:
        """Reply to small talk. Returns None without a model, on failure, or if a reply states facts."""
        if self._llm is None:
            return None
        try:
            reply = self._llm.invoke(build_converse_context(text, recent)).text.strip()
        except Exception:
            return None
        return None if not reply or has_investigation_facts(reply) else reply

    def _build(self):
        graph = StateGraph(AgentState)
        nodes = {
            "load_context": self._load_context,
            "route": self._route,
            "fixed_plan": self._fixed_plan,
            "llm_plan": self._llm_plan,
            "retrieve": self._retrieve,
            "rewrite": self._rewrite,
            "interpret": self._interpret,
            "execute": self._execute,
            "react": self._react,
            "unsupported": self._unsupported,
            "render_facts": self._render_facts,
            "compose": self._compose,
            "verify": self._verify,
            "repair": self._repair,
            "template_explain": self._template_explain,
            "finalize": self._finalize,
        }
        for name, node in nodes.items():
            graph.add_node(name, _timed(name, node))
        graph.set_entry_point("load_context")
        graph.add_conditional_edges(
            "load_context", lambda state: "finalize" if state.get("answer") else "route"
        )
        graph.add_conditional_edges("route", self._after_route)
        graph.add_conditional_edges(
            "fixed_plan", lambda state: "unsupported" if state["route"].reply else "render_facts"
        )
        graph.add_edge("llm_plan", "render_facts")
        graph.add_edge("retrieve", "render_facts")
        graph.add_edge("rewrite", "llm_plan")
        graph.add_conditional_edges("interpret", self._after_interpret)
        for name in ("execute", "react"):
            # A question stopped at the gate already has its answer: the approval request.
            graph.add_conditional_edges(name, lambda state: "finalize" if state.get("answer") else "render_facts")
        graph.add_edge("unsupported", "finalize")
        graph.add_conditional_edges("render_facts", self._after_facts)
        graph.add_conditional_edges("compose", lambda state: "verify" if state.get("draft") else "template_explain")
        graph.add_conditional_edges("verify", self._after_verify)
        graph.add_edge("repair", "verify")
        graph.add_edge("template_explain", "finalize")
        graph.add_edge("finalize", END)
        return graph.compile()

    def _load_context(self, state: AgentState) -> dict[str, Any]:
        """Select the snapshot. Without one there are no facts to report."""
        rows = self._tools.list_snapshots().data
        if not rows:
            return {
                "answer": "Nothing has been ingested yet. Run: depgraph ingest all",
                "answer_mode": "error",
                "snapshot_id": None,
            }
        wanted = self._settings.default_snapshot
        snapshot = next((row for row in rows if row["id"] == wanted), rows[-1])
        runner = ToolRunner(self._tools, snapshot["id"], state["log"])
        if self._settings.agent_variant in SCOPED_VARIANTS:
            gate = ScanGate(
                self._tools, snapshot["id"], self._settings.scan_budget_rows, self._settings.scan_max_calls,
                approved=state.get("approval") is not None, log=state["log"],
            )
            runner = GatedRunner(self._tools, snapshot["id"], state["log"], gate)
        return {"snapshot_id": snapshot["id"], "runner": runner}

    def _route(self, state: AgentState) -> dict[str, Any]:
        """Route with the model when one is set and INTENT_ROUTER is llm, otherwise with rules.

        CLI overrides always use rules, because they skip text parsing.
        """
        warnings = list(state["warnings"])
        variant = self._settings.agent_variant
        if variant != "routed":
            # Ablation versions keep only the rule guards. Everything else is free-form.
            route = guard_question(state["question"], state.get("overrides")) or Route("free_form")
            source = "rule" if route.intent != "free_form" else variant
        elif self._llm is not None and self._settings.intent_router == "llm" and not state.get("overrides"):
            route, source, notes = route_with_llm(self._llm, state["question"], state["log"])
            warnings += notes
        else:
            route, source = route_question(state["question"], state.get("overrides")), "rule"
        state["log"].add(
            "decision", "route", decision="route", source=source, intent=route.intent, plan=route.plan,
            packages=route.packages, version=route.version, overrides=route.overrides, advisory=route.advisory,
            gap=route.gap, reply=route.reply,
        )
        return {"route": route, "route_source": source, "warnings": warnings}

    def _after_route(self, state: AgentState) -> str:
        route = state["route"]
        if route.reply or route.intent == "out_of_scope":
            return "unsupported"
        if route.plan:
            return "fixed_plan"
        variant = self._settings.agent_variant
        if variant in SCOPED_VARIANTS:
            return "interpret"
        if variant == "v1":
            return "retrieve"
        if not self._llm:
            return "unsupported"
        return "rewrite" if variant == "v3" else "llm_plan"

    def _retrieve(self, state: AgentState) -> dict[str, Any]:
        """v1: graph RAG retrieval, with no model."""
        runner = state["runner"]
        graph_rag_retrieve(runner, state["question"], state["log"])
        return {"results": runner.results(), "failures": runner.failures}

    def _rewrite(self, state: AgentState) -> dict[str, Any]:
        """v3: rewrite the question for the planner. The answer still addresses the original."""
        text, notes = rewrite_query(self._llm, state["question"], state["log"])
        if text != state["question"]:
            text = f"{text}\n\nOriginal question, as asked: {state['question']}"
        return {"plan_question": text, "warnings": [*state["warnings"], *notes]}

    def _interpret(self, state: AgentState) -> dict[str, Any]:
        """Scoped agents: turn the question and the conversation into a checked interpretation.

        The model's interpretation is used if every identifier in it is grounded. Otherwise,
        or without a model, the rule router supplies one. An approval reuses the stored one.
        """
        log, question = state["log"], state["question"]
        context = state.get("context") or ConversationContext()
        plan = self._settings.agent_variant == "plan_execute"
        warnings = list(state["warnings"])
        pending = state.get("approval")
        # An approved question keeps the interpretation, and the source, it stopped with.
        interpretation, source = (pending.interpretation, pending.source) if pending else (None, "rules")
        if interpretation is None and self._llm is not None:
            found = interpret_with_model(self._llm, question, context, log, plan, state.get("overrides"))
            source = "rules_after_failure"
            if found is not None:
                found, problems, notes = check_interpretation(found, question, context, self._tools, state["snapshot_id"])
                if problems:
                    log.add("decision", "interpret", decision="interpretation_rejected", problems=problems)
                    source = "rules_after_rejection"
                else:
                    interpretation, source = found, "model"
                    warnings += notes
        if interpretation is None:
            ruled = interpret_with_rules(question, self._tools, state["snapshot_id"], state.get("overrides"))
            if isinstance(ruled, Refusal):
                log.add("decision", "interpret", decision="refused", source="rules")
                return {"route": Route("out_of_scope", reply=ruled.reply), "interpretation_source": "rules"}
            interpretation = ruled
        steps = []
        if not interpretation.clarify:
            steps = list(interpretation.steps) if isinstance(interpretation, PlanSpec) else []
            problems = check_steps(steps, interpretation.sub_questions) if steps else ["no plan from the model"]
            if problems:
                if plan and source == "model":
                    log.add("decision", "interpret", decision="plan_compiled", problems=problems)
                steps = compile_steps(interpretation)
            interpretation = interpretation.model_copy(update={"sub_questions": answered_by(interpretation, steps)})
        log.add("decision", "interpret", decision="interpretation", source=source,
                interpretation=describe_interpretation(interpretation),
                steps=[step.model_dump(exclude_defaults=True) for step in steps])
        rules = route_question(interpretation.standalone_question)
        route = Route(
            interpretation.intent, packages=tuple(interpretation.packages),
            install_path=interpretation.install_paths[0] if interpretation.install_paths else None,
            overrides={item.install_path: item.version for item in interpretation.overrides},
            reply=interpretation.clarify, gap=rules.gap if rules.intent == interpretation.intent else None,
        )
        return {
            "interpretation": interpretation, "plan_steps": steps, "interpretation_source": source, "route": route,
            "compose_question": compose_question(interpretation), "warnings": warnings,
        }

    def _after_interpret(self, state: AgentState) -> str:
        if state["route"].reply or state["route"].intent == "out_of_scope":
            return "unsupported"
        return "execute" if self._settings.agent_variant == "plan_execute" else "react"

    def _approval(self, state: AgentState, error: ApprovalRequired) -> dict[str, Any]:
        """Stop at the gate: the answer asks the user to approve the read or narrow the question."""
        pending = PendingApproval(
            state["question"], state["interpretation"], state.get("overrides"), state.get("followup"),
            error.rows, error.calls, error.parts, state.get("interpretation_source") or "rules",
        )
        state["log"].add("decision", "gate", decision="approval_required", rows=error.rows, calls=error.calls,
                         parts=error.parts)
        return {"answer": error.message(), "answer_mode": "approval_required", "pending_approval": pending}

    def _scoped_results(self, state: AgentState, warnings: list[str]) -> dict[str, Any]:
        runner = state["runner"]
        return {"results": merge_results(runner.results()), "failures": runner.failures,
                "warnings": list(dict.fromkeys(warnings))}

    def _execute(self, state: AgentState) -> dict[str, Any]:
        """Plan-and-execute: run the checked plan with no model, level by level."""
        try:
            outcomes = run_plan(state["runner"], state["plan_steps"], state["log"])
        except ApprovalRequired as error:
            return self._approval(state, error)
        found = gaps(state["interpretation"].sub_questions, outcomes)
        return self._scoped_results(state, [*state["warnings"], *found])

    def _react(self, state: AgentState) -> dict[str, Any]:
        """ReAct: the model picks each call from the results so far. Without a model, the compiled plan runs."""
        warnings = list(state["warnings"])
        try:
            if self._llm is None:
                outcomes = run_plan(state["runner"], state["plan_steps"], state["log"])
                warnings += gaps(state["interpretation"].sub_questions, outcomes)
            else:
                warnings += react(
                    self._llm, state["runner"], state["interpretation"], self._settings.react_max_rounds,
                    self._settings.react_max_calls, state["log"],
                )
        except ApprovalRequired as error:
            return self._approval(state, error)
        return self._scoped_results(state, warnings)

    def _fixed_plan(self, state: AgentState) -> dict[str, Any]:
        """Run a rule plan. A clarifying question replaces the facts."""
        runner = state["runner"]
        question = run_fixed_plan(runner, state["route"])
        if question:
            state["log"].add("decision", "fixed_plan", decision="clarify", reply=question)
            return {"route": _with_reply(state["route"], question)}
        return {"results": runner.results(), "failures": runner.failures}

    def _llm_plan(self, state: AgentState) -> dict[str, Any]:
        runner = state["runner"]
        warnings = list(state["warnings"])
        try:
            warnings += plan_with_llm(
                self._llm,
                runner,
                state.get("plan_question") or state["question"],
                self._settings.max_tool_rounds,
                self._settings.max_tool_calls,
                state["log"],
            )
        except Exception as error:
            warnings.append(f"The model could not plan this question: {error}")
            state["log"].add("decision", "plan", decision="planner_failed", error=str(error))
        return {"results": runner.results(), "failures": runner.failures, "warnings": warnings, "route_source": "llm"}

    def _unsupported(self, state: AgentState) -> dict[str, Any]:
        route = state["route"]
        reply = route.reply or SUPPORTED
        mode = "clarify" if route.intent != "out_of_scope" and route.reply else "unsupported"
        return {"answer": reply, "answer_mode": mode}

    def _render_facts(self, state: AgentState) -> dict[str, Any]:
        results = state["results"]
        cards, _ = build_cards(results, relations=self._settings.agent_variant in SCOPED_VARIANTS)
        state["log"].add(
            "cards", "render_facts", count=len(cards),
            cards=[{"label": card.label, "key": card.key, "claim": card.evidence.claim} for card in cards],
        )
        warnings = list(state["warnings"])
        warnings += [warning for result in results for warning in result.warnings]
        warnings += [
            f"{result.tool} shows {result.returned} of {result.total} rows." for result in results if result.truncated
        ]
        if len({result.graph_fingerprint for result in results if result.graph_fingerprint}) > 1:
            warnings.append("The graph changed during this run, so these results may be inconsistent.")
        return {
            "cards": cards,
            "facts_markdown": render_facts(results, cards),
            "warnings": list(dict.fromkeys(warnings)),
            "repair_attempts": 0,
            "llm_calls": 0,
        }

    def _after_facts(self, state: AgentState) -> str:
        if self._llm and state["results"] and state["cards"]:
            return "compose"
        return "template_explain"

    def _invoke_model(self, state: AgentState, messages: list[Any], stage: str) -> dict[str, Any]:
        """Call the model for a draft. A bad draft becomes an issue, and a dead model a warning."""
        model = self._llm.bind(format=ExplanationDraft.model_json_schema())
        calls = state["llm_calls"] + 1
        try:
            response = invoke_logged(model, messages, state["log"], stage)
        except Exception as error:
            warnings = [*state["warnings"], f"The model was unavailable, so a rule-based template was used: {error}"]
            return {"draft": None, "llm_calls": calls, "warnings": warnings}
        update = {"llm_calls": calls, "prompt_tokens": usage_of(response)["prompt_tokens"]}
        try:
            return {**update, "draft": parse_draft(response.text), "issues": []}
        except ValueError as error:
            return {
                **update,
                "draft": ExplanationDraft(),
                "issues": [Issue("schema", f"The output could not be parsed: {error}")],
            }

    def _compose(self, state: AgentState) -> dict[str, Any]:
        messages, report = build_compose_context(
            state.get("compose_question") or state["question"],
            state["route"].intent,
            state["cards"],
            state["results"],
            state["warnings"],
            self._settings.llm_context,
            state.get("followup"),
        )
        state["log"].add("context", "compose", **report)
        if messages is None:
            warning = "The evidence did not fit the model's context, so a rule-based template was used."
            return {"draft": None, "context_report": report, "warnings": [*state["warnings"], warning]}
        return {**self._invoke_model(state, messages, "compose"), "context_report": report}

    def _verify(self, state: AgentState) -> dict[str, Any]:
        issues = list(state.get("issues") or [])
        if not issues:
            issues = verify_draft(
                state["draft"],
                state["route"].intent,
                state["cards"],
                _registry(state),
                f"{state['facts_markdown']} {advisory_details(state['results'])}",
                _dev_paths(state["results"]),
            )
        state["log"].add(
            "verification", "verify", attempt=state["repair_attempts"] + 1, passed=not issues,
            issues=[{"category": issue.category, "message": issue.message} for issue in issues],
        )
        return {"issues": issues, "ever_rejected": bool(state.get("ever_rejected")) or bool(issues)}

    def _after_verify(self, state: AgentState) -> str:
        if not state["issues"]:
            return "finalize"
        if state["repair_attempts"] < self._settings.max_repair_attempts:
            return "repair"
        return "template_explain"

    def _repair(self, state: AgentState) -> dict[str, Any]:
        """Give the model one chance to fix the listed errors."""
        attempts = state["repair_attempts"] + 1
        messages = build_repair_context(state["draft"], state["issues"], state["cards"])
        update = self._invoke_model(state, messages, "repair")
        if update["draft"] is None:
            update["draft"] = ExplanationDraft()
            update["issues"] = [Issue("schema", "The model was unavailable during repair.")]
        return {**update, "repair_attempts": attempts}

    def _template_explain(self, state: AgentState) -> dict[str, Any]:
        """Replace any unverified text. Partly verified text is never mixed in."""
        reason = "no_llm" if self._llm is None else "draft_rejected" if state.get("issues") else "model_unavailable"
        if not state["results"]:
            reason = "no_results"
        state["log"].add("decision", "template_explain", decision="template", reason=reason)
        return {
            "draft": None,
            "explanation": template_explanation(state["route"], state["results"], state["failures"]),
            "answer_mode": "template" if state["results"] else "error",
        }

    def _finalize(self, state: AgentState) -> dict[str, Any]:
        if state.get("answer"):
            return {}
        route = state["route"]
        cards = state["cards"]
        draft = state.get("draft")
        update: dict[str, Any] = {}
        explanation = state.get("explanation", [])
        source = "Rule-based template"
        if draft is not None:
            labels = {card.evidence.id: card.label for card in cards}
            explanation = [
                f"{sentence.text} " + "".join(f"[{labels.get(item, item)}]" for item in sentence.evidence_ids)
                for sentence in draft.sentences()
            ]
            source = "LLM, verified"
            update["answer_mode"] = "llm_verified"
        limits = render_limits(route, state["results"], state["failures"])
        evidence = render_evidence(cards, _registry(state))
        answer = render_answer(
            state["question"],
            state.get("snapshot_id"),
            source,
            state["facts_markdown"],
            explanation,
            limits,
            evidence,
            state["warnings"],
        )
        state["log"].add("answer", "finalize", answer_mode=update.get("answer_mode") or state.get("answer_mode"))
        return {**update, "answer": answer}

    def _write_trace(self, state: AgentState, seconds: float) -> None:
        """Append one record per run. Settings and credentials are never included."""
        if self._trace_path is None:
            return
        runner = state.get("runner")
        route = state.get("route")
        record = {
            "run_id": uuid.uuid4().hex,
            "question": state["question"],
            "agent_variant": self._settings.agent_variant,
            "snapshot_id": state.get("snapshot_id"),
            "intent": route.intent if route else None,
            "route_source": state.get("route_source"),
            "interpretation_source": state.get("interpretation_source"),
            "tool_calls": runner.calls if runner else [],
            "llm_calls": state.get("llm_calls", 0),
            "prompt_tokens": state.get("prompt_tokens"),
            "context": state.get("context_report"),
            "verification": {
                "errors": [issue.category for issue in state.get("issues") or []],
                "repair_attempts": state.get("repair_attempts", 0),
            },
            "answer_mode": state.get("answer_mode"),
            "warnings": state.get("warnings", []),
            "seconds": round(seconds, 2),
        }
        self._trace_path.parent.mkdir(parents=True, exist_ok=True)
        with self._trace_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record, default=str) + "\n")


def _timed(name: str, node: Callable[[AgentState], dict[str, Any]]) -> Callable[[AgentState], dict[str, Any]]:
    """Record when each graph node runs and how long it takes."""

    def run(state: AgentState) -> dict[str, Any]:
        state["log"].show("node_start", name)
        started = time.monotonic()
        update = node(state)
        state["log"].add("node", name, wall_ms=round((time.monotonic() - started) * 1000))
        return update

    return run


def _with_reply(route: Route, reply: str) -> Route:
    """Return the route with fixed text in place of an answer."""
    return replace(route, reply=reply)
