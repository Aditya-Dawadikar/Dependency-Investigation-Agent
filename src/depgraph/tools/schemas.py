"""Typed results and errors shared by the investigation tools."""

from typing import Any, Literal

from pydantic import BaseModel, Field

EvidenceType = Literal["inventory", "edge", "advisory_rule", "derived"]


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


class Evidence(BaseModel):
    """A fact and the source location that supports it.

    The ID is a hash of the content, so the same fact has the same ID across runs.
    """
    id: str
    type: EvidenceType
    claim: str
    source_path: str | None = None
    source_sha256: str | None = None
    json_pointer: str | None = None
    value: Any = None


class ToolResult(BaseModel):
    """The standard result of a tool: its data, evidence, and warnings.

    truncated, total, and returned show whether data holds the complete result.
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
