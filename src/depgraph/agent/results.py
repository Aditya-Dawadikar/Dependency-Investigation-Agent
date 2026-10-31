"""Tool execution for one run: snapshot injection, the result store, and expansion."""

import hashlib
import json
from collections.abc import Callable
from typing import Any

from depgraph.tools.investigation import InvestigationTools
from depgraph.tools.schemas import ToolError, ToolResult

SNAPSHOT_FREE_TOOLS = {"list_snapshots", "find_version_across_snapshots"}


class ToolRunner:
    """Runs read-only tools and keeps every complete result under a handle.

    The snapshot always comes from this object, so a planner cannot change it. An identical
    call is reused rather than repeated.
    """

    def __init__(self, tools: InvestigationTools, snapshot: str):
        self._tools = tools
        self._snapshot = snapshot
        self._by_call: dict[str, str] = {}
        self.store: dict[str, ToolResult] = {}
        self.calls: list[dict[str, Any]] = []
        self.failures: list[str] = []

    def call(self, tool: str, **arguments: Any) -> ToolResult | None:
        """Run a tool once. A failure is recorded and returns None, not an empty result."""
        if tool not in SNAPSHOT_FREE_TOOLS:
            arguments = {"snapshot": self._snapshot, **arguments}
        key = json.dumps([tool, arguments], sort_keys=True, default=str)
        if key in self._by_call:
            return self.store[self._by_call[key]]

        self.calls.append({"tool": tool, "arguments": arguments})
        operation: Callable[..., ToolResult] = getattr(self._tools, tool)
        try:
            result = operation(**arguments)
        except ToolError as error:
            self.failures.append(str(error))
            return None
        except Exception as error:
            self.failures.append(f"{tool} failed: {error}")
            return None
        handle = "r_" + hashlib.sha256(key.encode()).hexdigest()[:8]
        self._by_call[key] = handle
        self.store[handle] = result
        return result

    def handle_of(self, result: ToolResult) -> str:
        """Return the handle of a stored result."""
        return next(handle for handle, stored in self.store.items() if stored is result)

    def results(self) -> list[ToolResult]:
        """Return stored results in the order they ran."""
        return list(self.store.values())

    def expand(self, handle: str, group_by: str | None = None, offset: int = 0, limit: int = 5) -> ToolResult:
        """Open a page of a stored result. This reads the store and runs no query.

        Args:
            handle: A handle from an earlier result.
            group_by: "parent" groups dependency paths by their last hop.
            offset: Index of the first row or group.
            limit: Largest number of rows or groups to return.

        Raises:
            ToolError: If the handle is unknown, or the result has no rows to expand.
        """
        stored = self.store.get(handle)
        if stored is None:
            raise ToolError(f"Unknown handle: {handle}")
        rows = [*stored.data, *stored.overflow] if isinstance(stored.data, list) else None
        if rows is None:
            raise ToolError(f"{stored.tool} has no rows to expand.")
        if group_by == "parent":
            groups: dict[str, list[Any]] = {}
            for row in rows:
                groups.setdefault(row["path"][-2], []).append(row)
            rows = [{"parent": name, "paths": len(items)} for name, items in sorted(groups.items())]
        elif group_by is not None:
            raise ToolError(f"Unknown grouping: {group_by}")
        page = rows[offset : offset + limit]
        return ToolResult(
            tool="expand",
            arguments={"handle": handle, "group_by": group_by, "offset": offset, "limit": limit},
            snapshot_id=stored.snapshot_id,
            graph_fingerprint=stored.graph_fingerprint,
            data=page,
            truncated=len(page) < len(rows),
            total=len(rows),
            returned=len(page),
        )
