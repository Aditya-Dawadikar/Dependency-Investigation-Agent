"""Model construction and parsing of model output."""

import json
import re
from typing import Any

from depgraph.agent.models import ExplanationDraft
from depgraph.config import Settings

_THINKING = re.compile(r"<think>.*?</think>", re.DOTALL)


class ConfigurationError(ValueError):
    """The LLM settings are invalid."""


def build_llm(settings: Settings) -> Any | None:
    """Return a chat model, or None in no-LLM mode.

    Raises:
        ConfigurationError: If the provider is unknown or a model is missing.
    """
    if settings.llm_provider == "none":
        return None
    if settings.llm_provider != "ollama":
        raise ConfigurationError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")
    if not settings.llm_model:
        raise ConfigurationError("LLM_MODEL must be set when LLM_PROVIDER is ollama.")
    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=settings.llm_model,
        base_url=settings.ollama_url,
        temperature=0,
        seed=settings.llm_seed,
        num_ctx=settings.llm_context,
        client_kwargs={"timeout": settings.llm_timeout_seconds},
        reasoning=False,
    )


def parse_draft(content: str) -> ExplanationDraft:
    """Parse model output into a draft.

    Raises:
        ValueError: If the output is not valid JSON in the expected shape.
    """
    return ExplanationDraft.model_validate(json.loads(_THINKING.sub("", content).strip()))
