"""Shared types for the agent: intents, routes, drafts, cards, and graph state."""

from dataclasses import dataclass, field
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field

from depgraph.tools.schemas import Evidence, ToolResult

Intent = Literal[
    "investigate_findings",
    "hypothetical_override",
    "assurance_limits",
    "production_impact",
    "trace_instance",
    "explain_advisory",
    "free_form",
    "out_of_scope",
]
# approval_required: the scoped agents stopped before a read over budget, and ask first.
# declined: the user said no, so nothing was read.
AnswerMode = Literal["llm_verified", "template", "error", "unsupported", "clarify", "approval_required", "declined"]


class Sentence(BaseModel):
    """One explanation sentence and the evidence it cites."""
    text: str
    evidence_ids: list[str] = Field(default_factory=list)


class ExplanationDraft(BaseModel):
    """The structured explanation the model must return."""
    summary: list[Sentence] = Field(default_factory=list)
    impact_or_trace: list[Sentence] = Field(default_factory=list)
    uncertainties: list[Sentence] = Field(default_factory=list)

    def sentences(self) -> list[Sentence]:
        """Return every sentence in reading order."""
        return [*self.summary, *self.impact_or_trace, *self.uncertainties]


@dataclass(frozen=True)
class Route:
    """The routing decision for a question.

    plan names the rule plan. reply holds fixed text for a refusal or a clarifying question.
    gap names an information gap that the answer must state.
    """
    intent: Intent
    plan: str | None = None
    packages: tuple[str, ...] = ()
    version: str | None = None
    install_path: str | None = None
    advisory: str | None = None
    overrides: dict[str, str] = field(default_factory=dict)
    reply: str | None = None
    gap: str | None = None


@dataclass(frozen=True)
class Card:
    """A compact evidence item shown to the model and the reader.

    brief is a shorter claim, used when the prompt must shrink.
    """
    label: str
    key: str
    evidence: Evidence
    brief: str


@dataclass(frozen=True)
class Issue:
    """One verification failure."""
    category: str
    message: str


class AgentState(TypedDict, total=False):
    """Everything one run knows. The model only sees views built from this state."""
    question: str
    overrides: dict[str, str] | None
    followup: str | None
    snapshot_id: str
    graph_fingerprint: str
    runner: Any
    log: Any

    route: Route
    plan_question: str

    # The scoped agents, plan_execute and react.
    context: Any
    approval: Any
    interpretation: Any
    interpretation_source: str
    plan_steps: list[Any]
    compose_question: str
    pending_approval: Any
    results: list[ToolResult]
    failures: list[str]
    route_source: Literal["rule", "llm"]

    facts_markdown: str
    cards: list[Card]
    draft: ExplanationDraft | None
    raw_draft: str
    issues: list[Issue]
    repair_attempts: int
    explanation: list[str]
    context_report: dict[str, Any]
    llm_calls: int
    prompt_tokens: int | None
    ever_rejected: bool

    answer: str
    answer_mode: AnswerMode
    warnings: list[str]
