"""Model construction and parsing of model output."""

import json
import re
from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel

from depgraph.agent.models import ExplanationDraft
from depgraph.config import Settings

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash"
_GEMINI_RETRIES = 2
_THINKING = re.compile(r"<think>.*?</think>", re.DOTALL)


class ConfigurationError(ValueError):
    """The LLM settings are invalid."""


class ModelUnavailable(RuntimeError):
    """No configured model could answer."""


class GeminiModel:
    """Gives Gemini the binding calls the agent uses, so the agent need not know the provider."""

    def __init__(self, model: Any):
        self._model = model

    def bind(self, *, format: dict[str, Any]) -> Any:
        """Require JSON output that follows a schema."""
        return self._model.bind(response_mime_type="application/json", response_json_schema=format)

    def bind_tools(self, tools: Sequence[dict[str, Any]]) -> Any:
        """Offer tools to the model."""
        return self._model.bind_tools(tools)


class FallbackModel:
    """Tries named models in order, and moves on when one raises an error.

    A bad reply is not an error here, because the verifier and repair step handle that.
    The response metadata records which model answered and why any earlier one did not.
    """

    def __init__(self, models: Sequence[tuple[str, Any]], secret: str = ""):
        self._models = list(models)
        self._secret = secret

    def _each(self, operation: Any) -> "FallbackModel":
        return FallbackModel([(name, operation(model)) for name, model in self._models], self._secret)

    def bind(self, **kwargs: Any) -> "FallbackModel":
        """Bind options on every model."""
        return self._each(lambda model: model.bind(**kwargs))

    def bind_tools(self, tools: Sequence[dict[str, Any]]) -> "FallbackModel":
        """Offer tools to every model."""
        return self._each(lambda model: model.bind_tools(tools))

    def _describe(self, name: str, error: Exception) -> str:
        text = f"{name}: {error}"
        return text.replace(self._secret, "[redacted]") if self._secret else text

    def invoke(self, messages: Sequence[Any]) -> Any:
        """Return the first model's reply that does not raise.

        Raises:
            ModelUnavailable: If every model raised an error.
        """
        errors: list[str] = []
        for name, model in self._models:
            try:
                response = model.invoke(messages)
            except Exception as error:
                errors.append(self._describe(name, error))
                continue
            response.response_metadata["answered_by"] = name
            if errors:
                response.response_metadata["fallback_reason"] = "; ".join(errors)
            return response
        raise ModelUnavailable("; ".join(errors))


def _build_ollama(settings: Settings, model: str) -> Any:
    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=model,
        base_url=settings.ollama_url,
        temperature=0,
        seed=settings.llm_seed,
        num_ctx=settings.llm_context,
        client_kwargs={"timeout": settings.llm_timeout_seconds},
        reasoning=False,
    )


def _build_gemini(settings: Settings) -> GeminiModel:
    from langchain_google_genai import ChatGoogleGenerativeAI

    return GeminiModel(
        ChatGoogleGenerativeAI(
            model=settings.llm_model or DEFAULT_GEMINI_MODEL,
            google_api_key=settings.gemini_api_key,
            temperature=0,
            seed=settings.llm_seed,
            timeout=settings.llm_timeout_seconds,
            max_retries=_GEMINI_RETRIES,
        )
    )


def build_llm(settings: Settings) -> Any | None:
    """Return a chat model, or None in no-LLM mode.

    With the gemini provider, Ollama is the fallback when OLLAMA_MODEL is set.

    Raises:
        ConfigurationError: If the provider is unknown, or a model or key is missing.
    """
    if settings.llm_provider == "none":
        return None
    if settings.llm_provider == "gemini":
        if not settings.gemini_api_key:
            raise ConfigurationError("GEMINI_API_KEY must be set when LLM_PROVIDER is gemini.")
        models = [(settings.llm_model or DEFAULT_GEMINI_MODEL, _build_gemini(settings))]
        if settings.ollama_model:
            models.append((settings.ollama_model, _build_ollama(settings, settings.ollama_model)))
        return FallbackModel(models, settings.gemini_api_key)
    if settings.llm_provider != "ollama":
        raise ConfigurationError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")
    if not settings.llm_model:
        raise ConfigurationError("LLM_MODEL must be set when LLM_PROVIDER is ollama.")
    return _build_ollama(settings, settings.llm_model)


def parse_output[T: BaseModel](content: str, schema: type[T]) -> T:
    """Parse model output into a schema.

    Raises:
        ValueError: If the output is not valid JSON in the expected shape.
    """
    return schema.model_validate(json.loads(_THINKING.sub("", content).strip()))


def parse_draft(content: str) -> ExplanationDraft:
    """Parse model output into a draft.

    Raises:
        ValueError: If the output is not valid JSON in the expected shape.
    """
    return parse_output(content, ExplanationDraft)
