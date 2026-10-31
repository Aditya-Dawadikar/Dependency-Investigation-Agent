"""Typed results and errors shared by the investigation tools."""

from typing import Any, Literal

from pydantic import BaseModel, Field

EvidenceType = Literal["inventory", "edge", "advisory_rule", "derived", "limit"]


class ToolError(ValueError):
    """Base class for invalid tool requests."""


class UnknownSnapshot(ToolError):
    """The snapshot does not exist."""


class UnknownInstance(ToolError):
    """No installed copy exists at the install path."""


class UnknownAdvisory(ToolError):
    """No advisory has that ID or alias."""


class InvalidVersion(ToolError):
    """An override version cannot be parsed."""


class InvalidOverride(ToolError):
    """An override request has nothing to change, or targets the application root."""


class Evidence(BaseModel):
    """A fact and the source location that supports it.

    The ID is a hash of the content, so the same fact has the same ID across runs.
    Derived evidence has no source location. Its derived_from lists the evidence it was built
    from. Limit evidence is a fixed statement of what the data cannot establish.
    """
    id: str
    type: EvidenceType
    claim: str
    source_path: str | None = None
    source_sha256: str | None = None
    json_pointer: str | None = None
    value: Any = None
    derived_from: list[str] = Field(default_factory=list)


class ToolResult(BaseModel):
    """The standard result of a tool: its data, evidence, and warnings.

    truncated, total, and returned show whether data holds the complete result.
    overflow keeps rows past a limit for the agent's result store. It is not serialized.
    """
    tool: str
    arguments: dict[str, Any]
    snapshot_id: str | None = None
    graph_fingerprint: str | None = None
    data: Any
    evidence: list[Evidence] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    truncated: bool = False
    total: int | None = None
    returned: int | None = None
    overflow: list[Any] = Field(default_factory=list, exclude=True)
