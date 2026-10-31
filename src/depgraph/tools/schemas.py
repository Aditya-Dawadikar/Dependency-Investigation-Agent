from typing import Any, Literal

from pydantic import BaseModel, Field

EvidenceType = Literal["inventory", "edge", "advisory_rule", "derived"]


class ToolError(ValueError):
    pass


class UnknownSnapshot(ToolError):
    pass


class UnknownInstance(ToolError):
    pass


class UnknownAdvisory(ToolError):
    pass


class InvalidVersion(ToolError):
    pass


class Evidence(BaseModel):
    id: str
    type: EvidenceType
    claim: str
    source_path: str | None = None
    source_sha256: str | None = None
    json_pointer: str | None = None
    value: Any = None


class ToolResult(BaseModel):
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
