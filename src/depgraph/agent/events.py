"""A complete, ordered record of what one run decided, called, and spent.

Events hold full prompts and model output, so a run can be read back step by step.
Settings and credentials are never recorded.
"""

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RunLog:
    """Ordered events for one question.

    echo, if set, receives every event as it happens, for live debugging. See agent/debug.py.
    """
    events: list[dict[str, Any]] = field(default_factory=list)
    _started: float = field(default_factory=time.monotonic)
    echo: Callable[[dict[str, Any]], None] | None = None

    def add(self, kind: str, stage: str, **details: Any) -> None:
        """Record one event with its order and time since the run began."""
        event = {
            "seq": len(self.events) + 1,
            "ms": round((time.monotonic() - self._started) * 1000),
            "kind": kind,
            "stage": stage,
            **details,
        }
        self.events.append(event)
        if self.echo is not None:
            self.echo(event)

    def show(self, kind: str, stage: str, **details: Any) -> None:
        """Send debug-only detail, such as raw tool data, to echo. Nothing is recorded."""
        if self.echo is not None:
            self.echo({"seq": None, "ms": round((time.monotonic() - self._started) * 1000),
                       "kind": kind, "stage": stage, **details})

    def of_kind(self, kind: str) -> list[dict[str, Any]]:
        """Return events of one kind, in order."""
        return [event for event in self.events if event["kind"] == kind]


def usage_of(response: Any) -> dict[str, Any]:
    """Read token counts and timings from a model response. Missing values stay None."""
    metadata = getattr(response, "response_metadata", None) or {}
    nanoseconds = {
        "total_ms": metadata.get("total_duration"),
        "load_ms": metadata.get("load_duration"),
        "prompt_ms": metadata.get("prompt_eval_duration"),
        "completion_ms": metadata.get("eval_duration"),
    }
    tokens = getattr(response, "usage_metadata", None) or {}
    prompt = metadata.get("prompt_eval_count", tokens.get("input_tokens"))
    completion = metadata.get("eval_count", tokens.get("output_tokens"))
    return {
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "total_tokens": None if prompt is None or completion is None else prompt + completion,
        **{key: None if value is None else round(value / 1_000_000) for key, value in nanoseconds.items()},
    }


def invoke_logged(model: Any, messages: Sequence[Any], log: RunLog, stage: str) -> Any:
    """Call a model and record the full prompt, the full reply, tokens, and time.

    Raises:
        Exception: Whatever the model raised, after it has been recorded.
    """
    prompt = [{"role": message.type, "content": message.content} for message in messages]
    log.show("llm_request", stage, prompt=prompt)
    started = time.monotonic()
    try:
        response = model.invoke(messages)
    except Exception as error:
        seconds = time.monotonic() - started
        log.add("llm_call", stage, prompt=prompt, error=str(error), wall_ms=round(seconds * 1000))
        raise
    metadata = getattr(response, "response_metadata", None) or {}
    log.add(
        "llm_call",
        stage,
        prompt=prompt,
        reply=response.text,
        tool_calls=[
            {"name": call["name"], "args": call.get("args")} for call in getattr(response, "tool_calls", None) or []
        ],
        wall_ms=round((time.monotonic() - started) * 1000),
        answered_by=metadata.get("answered_by"),
        fallback_reason=metadata.get("fallback_reason"),
        **usage_of(response),
    )
    return response
