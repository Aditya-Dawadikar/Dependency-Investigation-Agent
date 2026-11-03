"""The approval gate: a question reads only what it needs, and asks before reading a lot.

Before a batch of graph calls runs, cheap COUNT queries estimate the rows it would return.
If the question's total would pass the row budget or the call budget, the agent stops and
asks the user to approve the full read or narrow the question. Small questions never see
the gate. Approval resumes the same interpretation, so the model is not asked again.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from depgraph.agent.events import RunLog
from depgraph.agent.results import ToolRunner
from depgraph.tools.investigation import DEFAULT_PATH_LIMIT, InvestigationTools
from depgraph.tools.schemas import ToolResult

Call = tuple[str, dict[str, Any]]

DECLINED = (
    "Okay, I did not run that retrieval, so no answer was produced. Ask a narrower question, for example "
    "about one package, one install path, or production copies only."
)


class ApprovalRequired(Exception):
    """The next reads would pass the budget. Carries what they are and how large."""

    def __init__(self, rows: int, calls: int, budget_rows: int, budget_calls: int, parts: Sequence[str]):
        super().__init__(f"{rows} rows in {calls} calls is over the budget")
        self.rows = rows
        self.calls = calls
        self.budget_rows = budget_rows
        self.budget_calls = budget_calls
        self.parts = list(parts)

    def message(self) -> str:
        """The question to the user: what would be read, how much, and how to narrow it."""
        listed = "\n".join(f"- {part}" for part in self.parts)
        return (
            f"This question needs a large read: about {self.rows} rows in {self.calls} graph calls in total, "
            f"over the budget of {self.budget_rows} rows and {self.budget_calls} calls per question. "
            f"Nothing more has been read. The next reads would be:\n{listed}\n\n"
            'Reply "approve" to run the full read, or narrow the question, for example to one package, '
            "one install path, or production copies only."
        )


@dataclass
class PendingApproval:
    """A question stopped at the gate, kept so that approval resumes it unchanged."""
    question: str
    interpretation: Any
    overrides: dict[str, str] | None = None
    followup: str | None = None
    rows: int = 0
    calls: int = 0
    parts: list[str] = field(default_factory=list)
    source: str = "rules"


class ScanGate:
    """Counts the rows and calls one question reads, and stops it at the budget."""

    def __init__(self, tools: InvestigationTools, snapshot: str, budget_rows: int, budget_calls: int,
                 approved: bool = False, log: RunLog | None = None):
        self._tools = tools
        self._snapshot = snapshot
        self.budget_rows = budget_rows
        self.budget_calls = budget_calls
        self.approved = approved
        self._log = log or RunLog()
        self.rows = 0
        self.calls = 0
        self._admitted: set[str] = set()

    def estimate(self, tool: str, arguments: dict[str, Any]) -> int:
        """Estimate one call's rows. Tools without a count return one bounded object."""
        counted = {key: value for key, value in arguments.items() if key not in ("limit",)}
        if tool == "simulate_override":
            return 1
        rows = self._tools.count_rows(self._snapshot, tool, **counted)
        if rows is None:
            return 1
        if tool == "get_dependency_paths":
            return min(rows, arguments.get("limit", DEFAULT_PATH_LIMIT))
        return rows

    def admit(self, runner: ToolRunner, calls: Sequence[Call], labels: Sequence[str] = ()) -> None:
        """Let a batch of calls run, or raise ApprovalRequired. Calls already made cost nothing.

        Raises:
            ApprovalRequired: If the batch would take the question past either budget.
        """
        fresh = [(tool, args) for tool, args in calls if not runner.has_run(tool, **args)]
        fresh = [(tool, args) for tool, args in fresh if runner.key_of(tool, args)[1] not in self._admitted]
        if not fresh:
            return
        rows = sum(self.estimate(tool, args) for tool, args in fresh)
        over = self.rows + rows > self.budget_rows or self.calls + len(fresh) > self.budget_calls
        self._log.add(
            "decision", "gate", decision="over_budget" if over and not self.approved else "admitted",
            calls=len(fresh), rows=rows, total_rows=self.rows + rows, total_calls=self.calls + len(fresh),
            budget_rows=self.budget_rows, budget_calls=self.budget_calls, approved=self.approved,
        )
        if over and not self.approved:
            parts = list(labels) or [f"{tool} ({rows} rows)" for tool, _ in fresh]
            raise ApprovalRequired(self.rows + rows, self.calls + len(fresh), self.budget_rows, self.budget_calls,
                                   parts)
        self.rows += rows
        self.calls += len(fresh)
        self._admitted |= {runner.key_of(tool, args)[1] for tool, args in fresh}


class GatedRunner(ToolRunner):
    """A tool runner whose every new call passes the gate first."""

    def __init__(self, tools: InvestigationTools, snapshot: str, log: RunLog, gate: ScanGate):
        super().__init__(tools, snapshot, log)
        self.gate = gate

    def call(self, tool: str, **arguments: Any) -> ToolResult | None:
        """Run a tool once, after the gate admits it.

        Raises:
            ApprovalRequired: If the call would take the question past its budget.
        """
        self.gate.admit(self, [(tool, arguments)])
        return super().call(tool, **arguments)
