"""Provider selection, Gemini binding, and the fallback between models."""

import pytest
from langchain_core.messages import AIMessage

from depgraph.agent.events import RunLog, invoke_logged, usage_of
from depgraph.agent.llm import (
    ConfigurationError,
    FallbackModel,
    GeminiModel,
    ModelUnavailable,
    build_llm,
)
from depgraph.config import Settings

SECRET = "secret-key-value"


class Fake:
    """A model that returns a fixed reply or raises a fixed error, and records its bindings."""

    def __init__(self, reply: str = "", error: Exception | None = None):
        self.reply = reply
        self.error = error
        self.bound = None
        self.calls = 0

    def bind(self, **kwargs):
        self.bound = kwargs
        return self

    def bind_tools(self, tools):
        self.bound = tools
        return self

    def invoke(self, _):
        self.calls += 1
        if self.error:
            raise self.error
        return AIMessage(content=self.reply)


def settings(**values) -> Settings:
    return Settings("bolt://unused", "neo4j", "unused", **values)


def test_first_model_answers_without_touching_the_fallback():
    fallback = Fake("second")
    response = FallbackModel([("primary", Fake("first")), ("fallback", fallback)]).invoke([])
    assert response.text == "first"
    assert response.response_metadata["answered_by"] == "primary"
    assert "fallback_reason" not in response.response_metadata
    assert fallback.calls == 0


def test_error_moves_to_the_fallback_and_records_why():
    model = FallbackModel([("primary", Fake(error=RuntimeError("quota"))), ("fallback", Fake("second"))])
    response = model.invoke([])
    assert response.text == "second"
    assert response.response_metadata["answered_by"] == "fallback"
    assert "primary: quota" in response.response_metadata["fallback_reason"]


def test_every_model_failing_raises_without_the_key():
    model = FallbackModel(
        [("primary", Fake(error=RuntimeError(f"bad {SECRET}"))), ("fallback", Fake(error=RuntimeError("down")))],
        SECRET,
    )
    with pytest.raises(ModelUnavailable) as caught:
        model.invoke([])
    assert SECRET not in str(caught.value)
    assert "fallback: down" in str(caught.value)


def test_bindings_reach_every_model():
    first, second = Fake("one"), Fake("two")
    FallbackModel([("a", first), ("b", second)]).bind_tools(["tool"])
    assert first.bound == second.bound == ["tool"]


def test_gemini_turns_the_format_into_a_json_schema_request():
    inner = Fake()
    GeminiModel(inner).bind(format={"type": "object"})
    assert inner.bound == {"response_mime_type": "application/json", "response_json_schema": {"type": "object"}}


def test_gemini_needs_a_key():
    with pytest.raises(ConfigurationError):
        build_llm(settings(llm_provider="gemini"))


def test_ollama_is_the_fallback_only_when_named():
    alone = build_llm(settings(llm_provider="gemini", gemini_api_key=SECRET))
    paired = build_llm(settings(llm_provider="gemini", gemini_api_key=SECRET, ollama_model="local"))
    assert len(alone._models) == 1
    assert [name for name, _ in paired._models][1:] == ["local"]


def test_settings_repr_hides_the_key():
    assert SECRET not in repr(settings(gemini_api_key=SECRET))


def test_usage_reads_both_providers():
    ollama = AIMessage(content="", response_metadata={"prompt_eval_count": 3, "eval_count": 4})
    gemini = AIMessage(content="", usage_metadata={"input_tokens": 5, "output_tokens": 6, "total_tokens": 11})
    assert usage_of(ollama)["total_tokens"] == 7
    assert usage_of(gemini)["total_tokens"] == 11


def test_log_records_which_model_answered():
    log = RunLog()
    model = FallbackModel([("primary", Fake(error=RuntimeError("quota"))), ("fallback", Fake("reply"))])
    invoke_logged(model, [], log, "compose")
    event = log.of_kind("llm_call")[0]
    assert event["answered_by"] == "fallback"
    assert "quota" in event["fallback_reason"]
