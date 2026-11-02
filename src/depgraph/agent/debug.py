"""Debug log: every stage of a run, written to a file as it happens.

Turn it on with AGENT_DEBUG=1 or `depgraph ask --debug`. Each question gets its own file in
runs/debug/. It holds what goes into and out of each stage: the question, the route, the
entities v1 links, each tool call and all the data it returned, the digest the planner sees
each round, every model prompt and reply in full, the evidence cards, the context budget,
verification, and the answer mode.

Lines are flushed as they are written, so the file can be followed live:
    Get-Content runs/debug/<file>.log -Wait
"""

import json
import re
import time
from pathlib import Path
from typing import Any, TextIO

from depgraph.tools.schemas import ToolResult

DEBUG_DIR = Path("runs/debug")
_BAR = "=" * 100
_RULE = "-" * 100


def _json(value: Any) -> str:
    return json.dumps(value, indent=2, default=str, ensure_ascii=False)


def _indent(text: str, prefix: str = "      ") -> str:
    return prefix + text.replace("\n", "\n" + prefix)


def debug_path(question: str, variant: str, directory: Path = DEBUG_DIR) -> Path:
    """Return a new file name for one question: time, version, and the question's first words."""
    words = re.sub(r"[^a-z0-9]+", "-", question.lower()).strip("-")[:40].rstrip("-") or "question"
    return directory / f"{time.strftime('%Y%m%d-%H%M%S')}-{variant}-{words}.log"


class DebugLog:
    """Writes run-log events to one file. Pass an instance as RunLog(echo=...)."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self._file: TextIO = path.open("w", encoding="utf-8")

    def close(self) -> None:
        self._file.close()

    def _write(self, text: str = "") -> None:
        self._file.write(text + "\n")
        self._file.flush()

    def _head(self, event: dict[str, Any], title: str) -> None:
        seq = f"#{event['seq']}" if event.get("seq") else "  "
        self._write(f"[{event['ms']:>6} ms] {seq:>4} {title}")

    def _fields(self, event: dict[str, Any], skip: set[str]) -> None:
        for key, value in event.items():
            if key in {"seq", "ms", "kind", "stage"} | skip or value in (None, [], {}, ""):
                continue
            text = _json(value) if isinstance(value, (dict, list, tuple)) else str(value)
            self._write(_indent(f"{key}: {text}"))

    def _tool_data(self, result: ToolResult) -> None:
        self._write(f"      returned {result.returned} of {result.total} rows, truncated={result.truncated}, "
                    f"evidence items={len(result.evidence)}")
        self._write(_indent("data: " + _json(result.data)))
        if result.overflow:
            self._write(_indent("overflow (kept for expand, not in data): " + _json(result.overflow)))
        for item in result.evidence:
            self._write(f"      evidence {item.id} [{item.type}]: {item.claim}")
        for warning in result.warnings:
            self._write(f"      warning: {warning}")

    def _llm_request(self, event: dict[str, Any]) -> None:
        """The prompt, written before the call so a slow model does not look like a hang."""
        self._write(_RULE)
        self._head(event, f"MODEL CALL  stage={event['stage']}  (waiting for the reply...)")
        for message in event.get("prompt") or []:
            content = message["content"] if isinstance(message["content"], str) else _json(message["content"])
            self._write(f"  >>> {message['role'].upper()} ({len(content)} chars)")
            self._write(_indent(content, "    "))

    def _llm_call(self, event: dict[str, Any]) -> None:
        self._head(event, f"MODEL REPLY  stage={event['stage']}")
        if event.get("error"):
            self._write(f"  !!! ERROR: {event['error']}")
        else:
            self._write("  <<< REPLY")
            self._write(_indent(event.get("reply") or "(no text)", "    "))
            for call in event.get("tool_calls") or []:
                self._write(f"  <<< TOOL REQUEST {call['name']} {json.dumps(call.get('args'), default=str)}")
            self._write(
                f"  tokens prompt={event.get('prompt_tokens')} completion={event.get('completion_tokens')} "
                f"wall={event.get('wall_ms')} ms answered_by={event.get('answered_by')}"
            )
        self._write(_RULE)

    def __call__(self, event: dict[str, Any]) -> None:
        """Write one run-log event in a readable form."""
        kind = event["kind"]
        if kind == "question":
            self._write(_BAR)
            self._head(event, "QUESTION")
            self._fields(event, set())
            self._write(_BAR)
        elif kind == "node_start":
            self._write(f"\n>>> node {event['stage']}")
        elif kind == "node":
            self._head(event, f"<<< node {event['stage']} done in {event['wall_ms']} ms")
        elif kind == "llm_request":
            self._llm_request(event)
        elif kind == "llm_call":
            self._llm_call(event)
        elif kind == "tool_call":
            args = {key: value for key, value in event["arguments"].items() if key != "snapshot"}
            self._head(event, f"TOOL {event['tool']}({json.dumps(args, default=str)}) -> {event['status']}")
            if event["status"] == "reused":
                self._write("      same call as before: the stored result is reused, no graph read")
            if event.get("error"):
                self._write(f"      error: {event['error']}")
        elif kind == "tool_result":
            self._tool_data(event["result"])
        elif kind == "entities":
            self._head(event, "v1 ENTITY LINKING (string match on the question)")
            self._fields(event, set())
        elif kind == "planner_tools":
            self._head(event, f"PLANNER TOOLS bound to the model (max {event['max_rounds']} rounds, "
                              f"{event['max_calls']} calls)")
            for tool in event["tools"]:
                function = tool["function"]
                params = list(function["parameters"].get("properties", {}))
                self._write(f"      {function['name']}({', '.join(params)}): {function['description']}")
        elif kind == "planner_round":
            self._write(_RULE)
            self._head(event, f"PLANNER ROUND {event['round']}  calls so far={event['calls_made']}")
            self._write("      the planner sees only these digests of earlier results:")
            for line in event["digests"] or ["No calls yet."]:
                self._write(_indent(line, "        "))
        elif kind == "cards":
            self._head(event, f"EVIDENCE CARDS ({event['count']}), the facts the compose model may cite")
            for card in event["cards"]:
                self._write(f"      [{card['label']}] {card['claim']}")
        elif kind == "context":
            self._head(event, "COMPOSE CONTEXT BUDGET")
            self._fields(event, set())
        elif kind == "verification":
            status = "PASSED" if event["passed"] else "FAILED"
            self._head(event, f"VERIFY attempt {event['attempt']}: {status}")
            for issue in event["issues"]:
                self._write(f"      {issue['category']}: {issue['message']}")
        elif kind == "decision":
            self._head(event, f"DECISION {event['stage']}: {event.get('decision')}")
            self._fields(event, {"decision"})
        elif kind == "answer":
            self._write(_BAR)
            self._head(event, f"ANSWER mode={event.get('answer_mode')}")
            self._write(_BAR)
        elif kind == "final_answer":
            self._write("\nFINAL ANSWER TEXT")
            self._write(_indent(event.get("answer") or "(none)", "    "))
        else:
            self._head(event, f"{kind.upper()} {event['stage']}")
            self._fields(event, set())
