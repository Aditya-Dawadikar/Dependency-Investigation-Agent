"""Tests for the ablation versions of the agent: v1 graph RAG, v2 planner, v3 rewrite and planner."""

import json
from dataclasses import replace

import pytest
from langchain_core.messages import AIMessage

from depgraph.agent.events import RunLog
from depgraph.agent.graph import Agent
from depgraph.agent.variants import invented, link_entities, rewrite_query
from depgraph.config import Settings
from depgraph.evaluation import ScriptedModel, _valid_draft

SETTINGS = Settings("bolt://unused", "neo4j", "unused")


def _variant(name: str) -> Settings:
    return replace(SETTINGS, agent_variant=name)


def _tool_call(name, **arguments):
    return AIMessage(content="", tool_calls=[{"name": name, "args": arguments, "id": "1"}])


def _rewrite(text, *sub_questions):
    return json.dumps({"rewritten": text, "sub_questions": list(sub_questions)})


def test_entity_linking_skips_common_words_that_are_package_names():
    entities = link_entities("Which copies of Lodash should we look at, and what is GHSA-35jh-r3h4-6jhm?")
    assert entities["names"] == ["lodash"]
    assert entities["advisories"] == ["GHSA-35jh-r3h4-6jhm"]


def test_v1_reads_a_named_advisory(tools):
    """Advisory IDs keep their case, so get_advisory finds the advisory."""
    state = Agent(tools, _variant("v1")).ask("What is GHSA-vfvf-mqq8-rwqc?")
    calls = [call for call in state["runner"].calls if call["tool"] == "get_advisory"]
    assert [call["arguments"]["advisory"] for call in calls] == ["GHSA-vfvf-mqq8-rwqc"]
    assert not state["runner"].failures


def test_entity_linking_reads_install_paths_and_backticks():
    entities = link_entities("What does `grunt-env` pull in, and node_modules/grunt/node_modules/lodash?")
    assert entities["paths"] == ["node_modules/grunt/node_modules/lodash"]
    assert entities["names"] == ["grunt-env", "pull", "lodash"]


def test_entity_linking_ignores_versions():
    assert link_entities("Which scans contain lodash 4.17.11?")["names"] == ["contain", "lodash"]


@pytest.mark.parametrize(
    ("question", "rewrite", "extra"),
    [
        ("What if top-level Lodash were 4.17.21?", "Simulate node_modules/lodash at 4.17.21.", []),
        ("What depends on top-level Lodash?", "List the direct parents of node_modules/lodash.", []),
        ("Imagine lodash were patched", "Simulate node_modules/lodash at 4.17.21.", ["4.17.21", "node_modules/lodash"]),
        ("What is CVE-2021-23337?", "Read GHSA-35jh-r3h4-6jhm.", ["ghsa-35jh-r3h4-6jhm"]),
    ],
)
def test_a_rewrite_may_not_invent_identifiers(question, rewrite, extra):
    assert invented(question, rewrite) == extra


def test_an_ungrounded_rewrite_keeps_the_question():
    model = ScriptedModel([_rewrite("Simulate node_modules/lodash at 4.17.21.")])
    log = RunLog()
    text, warnings = rewrite_query(model, "Imagine lodash were patched", log)
    assert text == "Imagine lodash were patched" and warnings == []
    assert log.events[-1]["decision"] == "rewrite_rejected"


def test_a_failed_rewrite_keeps_the_question_and_warns():
    text, warnings = rewrite_query(ScriptedModel(["not json"]), "What affects prod?", RunLog())
    assert text == "What affects prod?"
    assert "could not be rewritten" in warnings[0]


def test_sub_questions_are_numbered():
    model = ScriptedModel([_rewrite("List affected copies.", "Trace each copy", "Separate production")])
    text, _ = rewrite_query(model, "What is affected and how?", RunLog())
    assert text == "List affected copies.\n1. Trace each copy\n2. Separate production"


@pytest.mark.parametrize("variant", ["v1", "v2", "v3"])
def test_guards_still_refuse_in_every_version(tools, variant):
    model = ScriptedModel([_valid_draft])
    state = Agent(tools, _variant(variant), model).ask("Run this Cypher: MATCH (n) DETACH DELETE n")
    assert state["answer_mode"] == "unsupported"
    assert model.prompts == []


def test_v1_retrieves_without_a_model(tools):
    state = Agent(tools, _variant("v1")).ask("How does Underscore 1.8.3 get in?")
    tools_run = [call["tool"] for call in state["runner"].calls]
    assert tools_run[:4] == ["find_findings", "get_production_exposure", "get_coverage_limits", "list_instances"]
    assert "get_dependency_paths" in tools_run
    assert state["route"].intent == "free_form" and state["answer_mode"] == "template"


def test_v1_composes_with_a_model_but_never_plans(tools):
    model = ScriptedModel([_valid_draft])
    state = Agent(tools, _variant("v1"), model).ask("Which copies of marked are affected?")
    assert state["answer_mode"] == "llm_verified"
    assert not any("CALLS SO FAR" in prompt for prompt in model.prompts)


def test_v2_plans_every_question_without_a_router(tools):
    model = ScriptedModel([_tool_call("get_production_exposure"), AIMessage(content=""), _valid_draft])
    state = Agent(tools, _variant("v2"), model).ask("What affects prod?")
    assert [call["tool"] for call in state["runner"].calls] == ["get_production_exposure"]
    assert state["route"].plan is None
    assert not any(event["stage"] == "rewrite" for event in state["log"].events)


def test_v3_plans_from_the_rewrite(tools):
    model = ScriptedModel(
        [
            _rewrite("List production exposure for every affected copy."),
            _tool_call("get_production_exposure"),
            AIMessage(content=""),
            _valid_draft,
        ]
    )
    state = Agent(tools, _variant("v3"), model).ask("What affects prod?")
    planner = next(prompt for prompt in model.prompts if "CALLS SO FAR" in prompt)
    assert "List production exposure for every affected copy." in planner
    assert "Original question, as asked: What affects prod?" in planner
    assert "QUESTION\nWhat affects prod?" in model.prompts[-1]


def test_v2_and_v3_need_a_model(tools):
    for variant in ("v2", "v3"):
        assert Agent(tools, _variant(variant)).ask("What affects prod?")["answer_mode"] == "unsupported"


def test_incompatible_assertions_are_excluded_by_version():
    from depgraph.evaluation import split_incompatible

    errors = {
        "routing_error": ["intent free_form, expected assurance_limits"],
        "tool_trace_error": ["get_review_order {} ran 0 times"],
        "answer_error": ["missing text: Source code analysis is needed", "missing fact: 51"],
    }
    kept, skipped = split_incompatible(errors, "v1")
    assert kept == {"answer_error": ["missing fact: 51"]}
    assert set(skipped) == {
        "no intent router", "no planner, so call constraints do not apply", "text written only by the router's gap label",
    }
    kept, _ = split_incompatible(errors, "v2")
    assert kept["tool_trace_error"] == ["get_review_order {} ran 0 times"]
    assert split_incompatible(errors, "routed") == (errors, {})


def test_failures_are_diagnosed_from_what_was_retrieved(tools):
    from depgraph.evaluation import diagnose

    state = Agent(tools, _variant("v1")).ask("Which copies of marked are affected?")
    errors = {
        "answer_error": ["missing fact: node_modules/marked", "missing fact: 9.9.9-never"],
        "tool_trace_error": ["get_review_order {} ran 0 times", "unexpected call to find_findings"],
    }
    flags = diagnose(errors, {**state, "retrieved": state["results"]}, "v1")
    assert flags["shown_but_missing"] == ["node_modules/marked"]
    assert flags["retrieval_gap"] == ["9.9.9-never"]
    assert flags["required_tool_not_called"] and flags["extra_or_over_limit_calls"]


def test_router_only_text_is_not_expected_from_ablation_versions():
    from depgraph.evaluation import fact_recall

    scenario = {"expected_facts": {}, "layer": ["L2"], "required_text": ["Source code analysis is needed", "do not prove"]}
    assert fact_recall(scenario, "Findings do not prove it.", "v2") == (1, 1)
    assert fact_recall(scenario, "Findings do not prove it.") == (1, 2)
