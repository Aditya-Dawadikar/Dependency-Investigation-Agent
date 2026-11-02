"""Tests for the multi-turn conversation scenarios and their scoring."""

from dataclasses import replace

import pytest

from conftest import SNAPSHOT
from depgraph.config import Settings
from depgraph.evaluation import _check_turns, load_scenarios, missing_components, run_agent_scenario

SETTINGS = Settings("bolt://unused", "neo4j", "unused")


def _scenario(scenario_id):
    return next(item for item in load_scenarios() if item["scenario_id"] == scenario_id)


def test_conversation_kinds():
    kinds = [item["conversation_kind"] for item in load_scenarios() if item["category"] == "conversation"]
    assert sorted(kinds) == ["failure_mode", "failure_mode", "happy_path", "happy_path", "happy_path", "stress"]
    for item in load_scenarios():
        if item["category"] == "conversation":
            assert len(item["expected_turns"]) == len(item["input"]["turns"])


@pytest.mark.parametrize("scenario_id", ["CONV-001", "CONV-002", "CONV-003", "CONV-004", "CONV-005", "CONV-006"])
def test_conversations_pass_with_rules(tools, scenario_id):
    errors, state = run_agent_scenario(_scenario(scenario_id), "rules", tools, SETTINGS, SNAPSHOT)
    assert errors == {}
    assert len(state["turns"]) == len(_scenario(scenario_id)["input"]["turns"])


def test_an_ambiguous_reference_runs_no_tools(tools):
    _, state = run_agent_scenario(_scenario("CONV-004"), "rules", tools, SETTINGS, SNAPSHOT)
    assert state["turns"][-1]["state"] is None and state["calls"] == []


def test_a_clarifying_conversation_needs_a_fixed_plan():
    scenario = _scenario("CONV-002")
    assert missing_components(scenario, "routed") == []
    assert all(missing_components(scenario, name) == ["clarifying_plan"] for name in ("v1", "v2", "v3"))


def test_turn_checks_report_each_kind_of_problem():
    scenario = {
        "expected_turns": [
            {"agent": True, "resolved": "How does marked get in?", "intent": "trace_instance"},
            {"agent": False, "output_contains": ["Which do you mean"]},
        ]
    }

    class Route:
        intent = "free_form"

    turns = [
        {"state": {"question": "How does it get in?", "route": Route(), "answer_mode": "template"}, "output": ""},
        {"state": {"question": "x", "route": Route(), "answer_mode": "template"}, "output": "guessed"},
    ]
    errors = _check_turns(scenario, turns, "rules")
    assert errors["routing_error"] == ["turn 1: intent free_form, expected trace_instance"]
    assert errors["conversation_error"] == [
        "turn 1: asked 'How does it get in?', expected 'How does marked get in?'",
        "turn 2: the agent ran",
        "turn 2: missing text: Which do you mean",
    ]


def test_v1_skips_turn_intents_but_still_checks_answers(tools):
    errors, state = run_agent_scenario(_scenario("CONV-003"), "rules", tools, replace(SETTINGS, agent_variant="v1"), SNAPSHOT)
    assert "no intent router" in state["not_applicable"]
    assert "answer_error" in errors and "retrieval_gap" in state["flags"]


def test_the_stress_conversation_has_10_to_15_turns():
    assert 10 <= len(_scenario("CONV-006")["input"]["turns"]) <= 15


def test_a_trace_card_keeps_the_finding_count(tools):
    """A trace runs no find_findings. The card must not claim the copy has no advisory."""
    from depgraph.agent.graph import Agent

    state = Agent(tools, SETTINGS).ask("How does marked get in?")
    claims = [card.evidence.claim for card in state["cards"]]
    assert any("marked@0.3.5 at node_modules/marked; 1 advisory finding, advisory IDs not retrieved" in claim for claim in claims)
    assert not any("no matched advisory" in claim for claim in claims)
