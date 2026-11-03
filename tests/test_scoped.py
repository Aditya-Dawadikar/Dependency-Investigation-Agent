"""Tests for the scoped agents: plan-and-execute and ReAct, with the interpreter and the gate."""

import json
from dataclasses import replace

import pytest
from langchain_core.messages import AIMessage

from conftest import SNAPSHOT
from depgraph.agent.chat import Chat
from depgraph.agent.events import RunLog
from depgraph.agent.executor import calls_for, levels, merge_results, run_plan
from depgraph.agent.gate import ApprovalRequired, GatedRunner, ScanGate
from depgraph.agent.graph import Agent
from depgraph.agent.react import checklist, digest
from depgraph.agent.scope import (
    ConversationContext,
    ForEach,
    Interpretation,
    KnownEntity,
    Override,
    PlanSpec,
    Step,
    StepArgs,
    SubQuestion,
    Where,
    check_interpretation,
    check_steps,
    compile_steps,
    entities_from_results,
    interpret_with_rules,
)
from depgraph.config import Settings
from depgraph.evaluation import ScriptedModel, _valid_draft

SETTINGS = Settings("bolt://unused", "neo4j", "unused")
RETIRE_UNDERSCORE = "node_modules/retire/node_modules/underscore"
MULTI_HOP = f"Which package brings {RETIRE_UNDERSCORE} in, and what else does that package depend on?"


def _variant(name: str, **values) -> Settings:
    return replace(SETTINGS, agent_variant=name, **values)


def _calls(state) -> list[tuple[str, dict]]:
    return [(call["tool"], {key: value for key, value in call["arguments"].items() if key != "snapshot"})
            for call in state["runner"].calls]


def _tool_call(name, **arguments):
    return AIMessage(content="", tool_calls=[{"name": name, "args": arguments, "id": name}])


def _multi_hop_plan(**update) -> str:
    plan = {
        "standalone_question": MULTI_HOP,
        "intent": "trace_instance",
        "install_paths": [RETIRE_UNDERSCORE],
        "sub_questions": [
            {"id": "q1", "text": "Which package brings it in?", "facts": ["parents"], "answered_by": ["s1"]},
            {"id": "q2", "text": "What else does that package depend on?", "facts": ["dependencies"],
             "answered_by": ["s2"]},
        ],
        "steps": [
            {"id": "s1", "fact": "parents", "args": {"install_paths": [RETIRE_UNDERSCORE]}},
            {"id": "s2", "fact": "dependencies", "for_each": {"step": "s1", "field": "install_path"}},
        ],
    }
    plan.update(update)
    return json.dumps(plan)


def _gated(tools, log=None, rows=200, calls=40):
    log = log or RunLog()
    return GatedRunner(tools, SNAPSHOT, log, ScanGate(tools, SNAPSHOT, rows, calls, log=log))


# ---------------------------------------------------------------- scoped tools


def test_scoped_filters_and_counts_match_the_rows(tools):
    scoped = tools.find_findings(SNAPSHOT, packages=["lodash", "marked"])
    assert {row["package"] for row in scoped.data} == {"lodash", "marked"}
    assert tools.count_rows(SNAPSHOT, "find_findings", packages=["lodash", "marked"]) == scoped.total == 10
    exposure = tools.get_production_exposure(SNAPSHOT, install_paths=["node_modules/marked"])
    assert [row["install_path"] for row in exposure.data] == ["node_modules/marked"]
    assert tools.count_rows(SNAPSHOT, "get_dependency_paths", install_path="node_modules/lodash") == 34
    assert tools.count_rows(SNAPSHOT, "get_coverage_limits") is None


def test_unscoped_calls_are_unchanged(tools):
    assert tools.find_findings(SNAPSHOT).arguments == {"package": None, "advisory": None, "install_path": None}
    assert tools.get_production_exposure(SNAPSHOT).arguments == {}
    assert tools.get_production_exposure(SNAPSHOT).total == 7


# ---------------------------------------------------------------- interpretation checks


def test_an_invented_version_or_unknown_path_is_rejected(tools):
    made_up = Interpretation(standalone_question="q", overrides=[Override(install_path="node_modules/lodash",
                                                                          version="4.17.21")])
    _, problems, _ = check_interpretation(made_up, "What if lodash were patched?", ConversationContext(), tools,
                                          SNAPSHOT)
    assert any("4.17.21" in problem for problem in problems)
    unknown = Interpretation(standalone_question="q", install_paths=["node_modules/nope"])
    _, problems, _ = check_interpretation(unknown, "How does node_modules/nope get in?", ConversationContext(), tools,
                                          SNAPSHOT)
    assert problems == ["unknown install path: node_modules/nope"]


def test_an_inferred_path_is_dropped_but_the_interpretation_stands(tools):
    """Seen live: the model inferred node_modules/retire from the nested path. It is not data."""
    found = PlanSpec(
        standalone_question=MULTI_HOP, install_paths=[RETIRE_UNDERSCORE, "node_modules/retire"],
        steps=[Step(id="s1", fact="dependencies", args=StepArgs(install_paths=["node_modules/retire"]))],
    )
    checked, problems, warnings = check_interpretation(found, MULTI_HOP, ConversationContext(), tools, SNAPSHOT)
    assert problems == []
    assert checked.install_paths == [RETIRE_UNDERSCORE]
    assert checked.steps[0].args.install_paths == [] and check_steps(checked.steps, [])
    assert warnings == ["Ignored node_modules/retire: it is not in the question, the conversation, or earlier results."]


def test_a_path_from_an_earlier_result_is_grounded(tools):
    context = ConversationContext([("How does x get in?", "How does x get in?")],
                                  [KnownEntity(1, "direct parent of x", "node_modules/retire", "retire", "1.1.6")])
    found = Interpretation(standalone_question="What does retire depend on?", install_paths=["node_modules/retire"])
    _, problems, _ = check_interpretation(found, "What else does its parent depend on?", context, tools, SNAPSHOT)
    assert problems == []


def test_packages_that_are_not_installed_are_dropped_with_a_warning(tools):
    found = Interpretation(standalone_question="q", packages=["lodash", "left-pad-nope"])
    checked, problems, warnings = check_interpretation(found, "lodash and left-pad-nope", ConversationContext(),
                                                       tools, SNAPSHOT)
    assert checked.packages == ["lodash"] and not problems
    assert warnings == ["No installed copy of left-pad-nope was found."]


def test_plan_checks_find_structural_errors():
    steps = [
        Step(id="s1", fact="dependencies", for_each=ForEach(step="s2", field="install_path")),
        Step(id="s2", fact="simulate"),
        Step(id="s3", fact="dependency_paths"),
    ]
    problems = check_steps(steps, [SubQuestion(id="q1", text="x", answered_by=["s9"])])
    assert "s1: uses s2, which is not an earlier step" in problems
    assert "s2: simulate needs overrides" in problems
    assert "s3: dependency_paths needs install paths" in problems
    assert "q1: answered by unknown step s9" in problems


# ---------------------------------------------------------------- compiling and running plans


def test_compiled_multi_hop_plan_takes_the_parent_from_the_first_step():
    found = Interpretation(standalone_question=MULTI_HOP, install_paths=[RETIRE_UNDERSCORE],
                           sub_questions=[SubQuestion(id="q1", text="x", facts=["parents", "dependencies"])])
    steps = compile_steps(found)
    assert [(step.fact, step.for_each.step if step.for_each else None) for step in steps] == [
        ("parents", None), ("dependencies", "s1")
    ]
    assert [[step.id for step in level] for level in levels(steps)] == [["s1"], ["s2"]]


def test_a_global_question_compiles_to_unscoped_reads():
    steps = compile_steps(Interpretation(standalone_question="What reaches production?", intent="production_impact"))
    assert steps[0].fact == "production_exposure" and steps[0].args == StepArgs()


def test_for_each_with_no_rows_makes_no_calls():
    step = Step(id="s2", fact="production_exposure", for_each=ForEach(step="s1", field="install_path"))
    assert calls_for(step, []) == []
    assert calls_for(step, None) == [("get_production_exposure", {})]


def test_the_executor_runs_a_where_filter(tools):
    steps = [
        Step(id="s1", fact="production_exposure"),
        Step(id="s2", fact="parents", for_each=ForEach(step="s1", field="install_path",
                                                       where=Where(exposure="production_path"))),
    ]
    runner = _gated(tools)
    outcomes = run_plan(runner, steps, RunLog())
    targets = sorted(call["arguments"]["install_path"] for call in runner.calls if call["tool"] == "get_direct_parents")
    assert targets == ["node_modules/marked", "node_modules/underscore"]
    assert outcomes["s2"].rows == 2


def test_merged_results_report_each_list_tool_once(tools):
    first = tools.find_findings(SNAPSHOT, packages=["marked"])
    second = tools.find_findings(SNAPSHOT, packages=["marked", "underscore"])
    merged = merge_results([first, second])
    assert len(merged) == 1 and merged[0].total == 3


def test_rules_interpret_a_findings_question_with_its_inventory(tools):
    found = interpret_with_rules("Which copies of marked are affected?", tools, SNAPSHOT)
    assert found.packages == ["marked"]
    assert found.sub_questions[0].facts[:2] == ["instances", "findings"]


# ---------------------------------------------------------------- the gate


def test_the_gate_stops_before_a_level_over_budget(tools):
    runner = _gated(tools, rows=20)
    steps = compile_steps(Interpretation(standalone_question="Every affected copy and its paths",
                                         intent="investigate_findings"))
    with pytest.raises(ApprovalRequired) as stopped:
        run_plan(runner, steps, RunLog())
    assert [call["tool"] for call in runner.calls] == ["find_findings"]
    assert stopped.value.rows > 20 and "dependency_paths" in stopped.value.message()


def test_approval_resumes_the_stored_interpretation_without_a_model_call(tools):
    model = ScriptedModel([_multi_hop_plan(), _valid_draft])
    agent = Agent(tools, _variant("plan_execute", scan_budget_rows=1), model)
    first = agent.ask(MULTI_HOP)
    assert first["answer_mode"] == "approval_required"
    prompts = len(model.prompts)
    second = agent.ask(MULTI_HOP, approval=first["pending_approval"])
    assert second["answer_mode"] == "llm_verified"
    assert len(model.prompts) == prompts + 1, "only the compose call is new"
    assert ("get_direct_dependencies", {"install_path": "node_modules/retire"}) in _calls(second)


def test_a_declined_read_answers_without_data(tools):
    agent = Agent(tools, _variant("plan_execute", scan_budget_rows=1))
    pending = agent.ask("Which copies of lodash are affected?")["pending_approval"]
    state = agent.decline(pending)
    assert state["answer_mode"] == "declined" and "did not run" in state["answer"]


# ---------------------------------------------------------------- plan-and-execute


def test_plan_execute_runs_the_model_plan_once(tools):
    state = Agent(tools, _variant("plan_execute"), ScriptedModel([_multi_hop_plan(), _valid_draft])).ask(MULTI_HOP)
    assert state["interpretation_source"] == "model"
    assert _calls(state) == [
        ("get_direct_parents", {"install_path": RETIRE_UNDERSCORE}),
        ("get_direct_dependencies", {"install_path": "node_modules/retire"}),
    ]
    assert "walkdir" in state["answer"]


def test_an_ungrounded_plan_falls_back_to_the_rules(tools):
    plan = _multi_hop_plan(overrides=[{"install_path": "node_modules/retire", "version": "9.9.9"}])
    state = Agent(tools, _variant("plan_execute"), ScriptedModel([plan, _valid_draft])).ask(MULTI_HOP)
    assert state["interpretation_source"] == "rules_after_rejection"


def test_an_invalid_plan_is_compiled_from_the_facts(tools):
    plan = _multi_hop_plan(steps=[{"id": "s1", "fact": "dependencies"}])
    state = Agent(tools, _variant("plan_execute"), ScriptedModel([plan, _valid_draft])).ask(MULTI_HOP)
    decisions = [event.get("decision") for event in state["log"].events if event.get("stage") == "interpret"]
    assert "plan_compiled" in decisions
    assert ("get_direct_dependencies", {"install_path": "node_modules/retire"}) in _calls(state)


# ---------------------------------------------------------------- ReAct termination


def _react_agent(tools, outputs, **values):
    interpretation = json.loads(_multi_hop_plan())
    interpretation.pop("steps")
    return Agent(tools, _variant("react", **values), ScriptedModel([json.dumps(interpretation), *outputs, _valid_draft]))


def _stop(state) -> dict:
    return next(event for event in state["log"].events if event.get("decision") == "stop")


def test_react_stops_on_finish_once_the_checklist_is_done(tools):
    state = _react_agent(tools, [
        _tool_call("get_direct_parents", install_path=RETIRE_UNDERSCORE),
        _tool_call("get_direct_dependencies", install_path="node_modules/retire"),
        _tool_call("finish", reason="done"),
    ]).ask(MULTI_HOP)
    assert _stop(state)["reason"] == "finished"
    assert len(_calls(state)) == 2 and not state["warnings"]


def test_react_blocks_repeats_and_stops_without_progress(tools):
    parents = _tool_call("get_direct_parents", install_path=RETIRE_UNDERSCORE)
    state = _react_agent(tools, [parents, parents]).ask(MULTI_HOP)
    assert _stop(state)["reason"] == "no_progress"
    assert len(_calls(state)) == 1
    assert any("Not retrieved: dependencies" in warning for warning in state["warnings"])


def test_react_reminds_once_then_accepts_a_stop_with_gaps(tools):
    no_calls = AIMessage(content="I have enough.")
    state = _react_agent(tools, [_tool_call("get_direct_parents", install_path=RETIRE_UNDERSCORE), no_calls,
                                 no_calls]).ask(MULTI_HOP)
    decisions = [event.get("decision") for event in state["log"].events if event.get("stage") == "react"]
    assert decisions.count("stop_rejected") == 1
    assert _stop(state)["reason"] == "finished_with_gaps"


def test_react_ends_one_round_after_the_checklist_is_done(tools):
    state = _react_agent(tools, [
        _tool_call("get_direct_parents", install_path=RETIRE_UNDERSCORE),
        _tool_call("get_direct_dependencies", install_path="node_modules/retire"),
        _tool_call("get_coverage_limits"),
    ]).ask(MULTI_HOP)
    assert _stop(state)["reason"] == "checklist_complete"


def test_react_with_nothing_retrieved_falls_back_to_the_compiled_plan(tools):
    state = _react_agent(tools, [AIMessage(content="no"), AIMessage(content="no")]).ask(MULTI_HOP)
    assert any(event.get("decision") == "fallback_plan" for event in state["log"].events)
    assert ("get_direct_dependencies", {"install_path": "node_modules/retire"}) in _calls(state)


def test_react_reports_the_call_cap_as_a_limit(tools):
    calls = [_tool_call("get_direct_parents", install_path=path) for path in
             ("node_modules/marked", "node_modules/underscore", "node_modules/lodash")]
    state = _react_agent(tools, calls, react_max_calls=2).ask(MULTI_HOP)
    assert _stop(state)["reason"] == "call_limit"
    assert any("limit of 2" in warning for warning in state["warnings"])


def test_the_react_digest_shows_key_fields_but_never_advisory_text(tools):
    advisory = tools.get_advisory(SNAPSHOT, "GHSA-vfvf-mqq8-rwqc")
    text = digest("r_1", advisory)
    assert "GHSA-vfvf-mqq8-rwqc" in text and str(advisory.data["details"])[:40] not in text
    findings = digest("r_2", tools.find_findings(SNAPSHOT, packages=["marked"]))
    assert "marked@0.3.5 at node_modules/marked: GHSA-vfvf-mqq8-rwqc" in findings


def test_a_parent_found_on_the_way_completes_a_per_copy_item(tools):
    found = Interpretation(standalone_question=MULTI_HOP, install_paths=[RETIRE_UNDERSCORE],
                           sub_questions=[SubQuestion(id="q1", text="x", facts=["dependencies"])])
    result = tools.get_direct_dependencies(SNAPSHOT, "node_modules/retire")
    assert checklist(found, [result]) == [("x", "dependencies", True)]


# ---------------------------------------------------------------- benchmark report


def test_the_benchmark_compares_plan_execute_with_react(tools, tmp_path, monkeypatch):
    import importlib.util
    from pathlib import Path

    from depgraph.evaluation import load_scenarios, run_agent_scenario

    spec = importlib.util.spec_from_file_location("run_evals", Path("scripts/run_evals.py"))
    benchmark = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(benchmark)
    monkeypatch.setattr(benchmark, "run_agent_scenario",
                        lambda scenario, _, *args: run_agent_scenario(scenario, "rules", *args))
    scenario = next(item for item in load_scenarios() if item["scenario_id"] == "APPROVE-001")
    info = {"provider": "gemini", "model": "tested", "gpu_share": None}
    meta = {"runs": 1, "seeds": [42], "scenarios": 1, "assessment": 0, "commit": "x", "fingerprint": "f",
            "context": 8192, "judge_model": "none", "model": "tested"}
    results = {}
    for name in ("plan_execute", "react"):
        folder = tmp_path / name
        for part in ("events", "answers", "judge"):
            (folder / part).mkdir(parents=True)
        row = benchmark._run_one(scenario, tools, _variant(name), SNAPSHOT, folder, None)
        assert row["approvals"] == 1 and row["rows_read"] > 20 and row["interpretation_source"] == "rules"
        run = {"run": 1, "seed": 42, "seconds": 1, "fingerprint_unchanged": True, "scenarios": [row]}
        results[name] = {"runs": [run], "summary": benchmark._aggregate([run], info, {**meta, "variant": name})}
    report = benchmark._render_comparison(benchmark._compare(results, meta))
    assert "Planning step by step (plan_execute to react)" in report
    assert "## Scope, approval, and termination" in report
    assert "| Approvals requested | 1 | 1 |" in report


# ---------------------------------------------------------------- chat: register and approval


def test_the_register_keeps_tool_entities_but_not_simulated_versions(tools):
    simulated = tools.simulate_override(SNAPSHOT, {"node_modules/lodash": "4.17.21"})
    parents = tools.get_direct_parents(SNAPSHOT, RETIRE_UNDERSCORE)
    entities = entities_from_results([simulated, parents], 1)
    assert KnownEntity(1, "copy in a simulation", "node_modules/lodash") in entities
    assert not any(entity.version == "4.17.21" for entity in entities)
    assert any(entity.install_path == "node_modules/retire" for entity in entities)


def test_chat_sends_earlier_results_to_the_interpreter(tools):
    trace = json.dumps({"standalone_question": "How does it get in?", "install_paths": [RETIRE_UNDERSCORE],
                        "sub_questions": [{"id": "q1", "text": "x", "facts": ["parents"]}]})
    model = ScriptedModel([trace, _valid_draft, _multi_hop_plan(), _valid_draft])
    chat = Chat(Agent(tools, _variant("plan_execute"), model), lambda _: None)
    chat.handle(f"How does {RETIRE_UNDERSCORE} get into the application?")
    chat.handle("What else does its parent depend on?")
    interpret = [prompt for prompt in model.prompts if "KNOWN ENTITIES" in prompt]
    assert "node_modules/retire" in interpret[-1].split("KNOWN ENTITIES (from earlier tool results)")[1]


def test_chat_approves_and_declines_a_large_read(tools):
    shown: list[str] = []
    chat = Chat(Agent(tools, _variant("plan_execute", scan_budget_rows=5)), shown.append)
    chat.handle("Which copies of lodash are affected?")
    assert any('Reply "approve"' in line for line in shown)
    shown.clear()
    chat.handle("yes")
    assert any("(Approved:" in line for line in shown) and any("node_modules/nyc/node_modules/lodash" in line
                                                                for line in shown)
    chat.handle("Which copies of lodash are affected?")
    shown.clear()
    chat.handle("no")
    assert any("did not run that retrieval" in line for line in shown)
    shown.clear()
    chat.handle("/approve")
    assert shown == ["Nothing is waiting for approval."]
