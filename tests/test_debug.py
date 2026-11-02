from depgraph.agent.debug import DebugLog, debug_path
from depgraph.agent.events import RunLog
from depgraph.tools.schemas import ToolResult


def test_echo_sees_recorded_and_debug_only_events():
    seen = []
    log = RunLog(echo=seen.append)
    log.add("decision", "route", decision="route")
    log.show("node_start", "route")
    assert [event["kind"] for event in seen] == ["decision", "node_start"]
    assert [event["kind"] for event in log.events] == ["decision"]


def test_show_without_echo_does_nothing():
    log = RunLog()
    log.show("node_start", "route")
    assert log.events == []


def test_debug_path_names_the_version_and_question(tmp_path):
    path = debug_path("Which copies of lodash are affected?", "v2", tmp_path)
    assert path.parent == tmp_path
    assert path.name.endswith("-v2-which-copies-of-lodash-are-affected.log")


def test_debug_log_writes_every_kind_in_full(tmp_path):
    rows = [{"install_path": f"node_modules/p{i}"} for i in range(30)]
    result = ToolResult(tool="find_findings", arguments={}, data=rows, returned=30, total=30)
    events = [
        {"kind": "question", "question": "Q?"},
        {"kind": "node_start", "stage": "route"},
        {"kind": "node", "stage": "route", "wall_ms": 1},
        {"kind": "entities", "stage": "retrieve", "names": ["lodash"]},
        {"kind": "planner_tools", "stage": "plan", "max_rounds": 4, "max_calls": 12,
         "tools": [{"function": {"name": "expand", "description": "Open a page.", "parameters": {}}}]},
        {"kind": "planner_round", "stage": "plan", "round": 1, "calls_made": 0, "digests": []},
        {"kind": "llm_request", "stage": "plan", "prompt": [{"role": "system", "content": "rules"}]},
        {"kind": "llm_call", "stage": "plan", "reply": "", "tool_calls": [{"name": "expand", "args": {}}]},
        {"kind": "tool_call", "stage": "execute", "tool": "find_findings", "arguments": {"snapshot": "s"}, "status": "ok"},
        {"kind": "tool_result", "stage": "execute", "result": result},
        {"kind": "cards", "stage": "render_facts", "count": 1, "cards": [{"label": "F1", "claim": "c"}]},
        {"kind": "verification", "stage": "verify", "attempt": 1, "passed": False,
         "issues": [{"category": "schema", "message": "m"}]},
        {"kind": "decision", "stage": "plan", "decision": "stop"},
        {"kind": "answer", "stage": "finalize", "answer_mode": "llm_verified"},
        {"kind": "final_answer", "stage": "finalize", "answer": "The answer."},
        {"kind": "other", "stage": "x"},
    ]
    debug = DebugLog(tmp_path / "run.log")
    for event in events:
        debug({"seq": 1, "ms": 0, "stage": "", **event})
    debug.close()
    text = (tmp_path / "run.log").read_text(encoding="utf-8")
    assert "node_modules/p29" in text
    assert "No calls yet." in text
    assert "VERIFY attempt 1: FAILED" in text
    assert "The answer." in text
