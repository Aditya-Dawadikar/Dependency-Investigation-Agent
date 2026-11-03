"""The interactive shell. Each line runs one turn through the stateless agent."""

import json
import re
import time
from collections.abc import Callable
from typing import Any

from depgraph.agent.memory import Session
from depgraph.agent.router import BRIEF_QUESTIONS, SUPPORTED
from depgraph.agent.style import Theme

PROMPT = "\nyou> "
HELP = """Ask a question, or use q1, q2, or q3 for the brief's questions.

Follow-ups work, for example:
  How does marked get in?
  What if it were 0.8.0?
  What about underscore?

Commands:
  /help      Show this help
  /history   List this session's questions
  /trace     Turn tool call details on or off
  /approve   Run a large read the agent asked about (also "yes" or "approve")
  /decline   Skip it (also "no")
  /new       Start over and forget this session
  /exit      Leave (also /quit, or Ctrl+D)

You can also just talk: say hello, or ask "why?" or "explain that simply" after an answer.

Ctrl+C cancels a running question."""


_HELLO = re.compile(r"^\s*(hi|hello|hey|yo|good (morning|afternoon|evening))\b", re.IGNORECASE)
_THANKS = re.compile(r"\b(thanks|thank you|thx|cheers)\b", re.IGNORECASE)
_APPROVE = re.compile(
    r"^\s*(/approve|approved?|yes|y|yep|ok(ay)?|sure|go ahead|proceed|do it|run it)\b", re.IGNORECASE
)
_DECLINE = re.compile(r"^\s*(/decline|declined?|no|n|nope|cancel|stop|skip|don'?t)\b", re.IGNORECASE)
_FOLLOWUP_FAILED = (
    "I could not write a checked reply to that, so the last answer stands. "
    "Try asking a specific question about the records."
)


def _plain_reply(text: str) -> str:
    """Answer small talk without a model."""
    if _THANKS.search(text):
        return f"You're welcome. {SUPPORTED}"
    return f"Hello. {SUPPORTED}" if _HELLO.search(text) else SUPPORTED


def format_trace(state: dict[str, Any]) -> str:
    """Describe how an answer was produced: the route, mode, tool calls, and context."""
    route = state.get("route")
    runner = state.get("runner")
    calls = runner.calls if runner else []
    lines = [
        "--- trace",
        f"intent: {route.intent if route else None} (source: {state.get('route_source') or 'rule'})",
        f"mode: {state.get('answer_mode')}",
        f"tool calls: {len(calls)}",
    ]
    for call in calls:
        arguments = {key: value for key, value in call["arguments"].items() if key != "snapshot"}
        lines.append(f"  {call['tool']} {json.dumps(arguments)}")
    lines.append(f"context: {state.get('context_report')}")
    return "\n".join(lines)


def _footer(state: dict[str, Any], seconds: float) -> str:
    """Say how the answer was made, including when the fallback model wrote it."""
    calls = state["log"].of_kind("llm_call") if state.get("log") else []
    answered = [call["answered_by"] for call in calls if call.get("answered_by")]
    parts = [str(state.get("answer_mode")), f"{seconds:.1f} s"]
    if answered:
        parts.append(answered[-1])
    if any(call.get("fallback_reason") for call in calls):
        parts.append("fallback used")
    return f"[{', '.join(parts)}]"


class Chat:
    """Holds one session and handles one typed line at a time."""

    def __init__(self, agent: Any, output: Callable[[str], None] = print, theme: Theme = Theme()):
        self._agent = agent
        self._output = output
        self._theme = theme
        self._scoped = bool(getattr(agent, "scoped", False))
        self._session = Session(defer_references=bool(getattr(agent, "interprets_context", False)))
        self._trace = False

    def handle(self, line: str) -> bool:
        """Handle one line. Returns False when the shell should close."""
        text = line.strip()
        if not text:
            return True
        if text.lower() in ("/approve", "/decline"):
            self._turn(text)
            return True
        if text.startswith("/"):
            return self._command(text.lower())
        self._turn(BRIEF_QUESTIONS.get(text.lower(), text))
        return True

    def _command(self, command: str) -> bool:
        if command in ("/exit", "/quit"):
            return False
        if command == "/help":
            self._output(HELP)
        elif command == "/new":
            self._session.reset()
            self._output("Started over.")
        elif command == "/trace":
            self._trace = not self._trace
            self._output(f"Trace is {'on' if self._trace else 'off'}.")
        elif command == "/history":
            turns = self._session.turns
            lines = [f"{index}. {turn.resolved} [{turn.answer_mode}]" for index, turn in enumerate(turns, start=1)]
            self._output("\n".join(lines) or "No questions yet.")
        else:
            self._output("Unknown command. Type /help.")
        return True

    def _turn(self, text: str) -> None:
        """Run one turn. An error ends the turn and keeps the session open."""
        pending = self._session.pending_approval
        if pending is not None:
            if _APPROVE.match(text):
                self._output(self._theme.note(f"(Approved: {pending.question})"))
                self._ask(text, pending.question, pending.followup, approval=pending)
                return
            if _DECLINE.match(text):
                state = self._agent.decline(pending)
                self._session.record(text, pending.question, state)
                self._output(f"\n{state['answer']}")
                return
            self._session.pending_approval = None
        if text.lower() in ("/approve", "/decline"):
            self._output("Nothing is waiting for approval.")
            return
        resolution = self._session.resolve(text)
        if resolution.reply:
            self._output(f"\n{resolution.reply}")
            return
        if resolution.chat:
            self._chat(text)
            return
        if resolution.rewritten:
            self._output(self._theme.note(f"(Taking that as: {resolution.question})"))
        if resolution.followup:
            self._output(self._theme.note(f"(Following up on: {resolution.question})"))
        self._ask(text, resolution.question, resolution.followup)

    def _ask(self, text: str, question: str, followup: str | None, approval: Any = None) -> None:
        """Send one question to the agent and show the answer."""
        self._output(self._theme.note("Working..."))
        started = time.monotonic()
        extra: dict[str, Any] = {}
        if self._scoped:
            extra = {"context": self._session.context(), "approval": approval}
        try:
            state = self._agent.ask(question, followup=followup, **extra)
        except KeyboardInterrupt:
            self._output("Cancelled.")
            return
        except Exception as error:
            self._output(self._theme.error(f"That question failed, and the session is still open: {error}"))
            return
        self._session.record(text, question, state)
        asking = state.get("answer_mode") == "approval_required"
        reply = _followup_reply(state) if followup and not asking else state["answer"]
        self._output(f"\n{self._theme.answer(reply)}")
        if self._trace:
            self._output(f"\n{self._theme.note(format_trace(state))}")
        self._output(f"\n{self._theme.note(_footer(state, time.monotonic() - started))}")

    def _chat(self, text: str) -> None:
        """Make small talk. It uses no tools, so it can never be the source of a finding."""
        try:
            reply = self._agent.converse(text, self._session.chatter) or _plain_reply(text)
        except KeyboardInterrupt:
            self._output("Cancelled.")
            return
        self._session.remember_chat(text, reply)
        self._output(f"\n{reply}")


def _followup_reply(state: dict[str, Any]) -> str:
    """Show only the verified sentences, since the full report was shown a turn ago."""
    draft = state.get("draft")
    if state.get("answer_mode") != "llm_verified" or draft is None:
        return _FOLLOWUP_FAILED
    return " ".join(sentence.text for sentence in draft.sentences())


def run_chat(
    agent: Any,
    banner: str,
    read: Callable[[str], str] = input,
    output: Callable[[str], None] = print,
    theme: Theme = Theme(),
) -> None:
    """Read lines until the user leaves."""
    chat = Chat(agent, output, theme)
    output(theme.note(banner))
    while True:
        try:
            line = read(theme.prompt(PROMPT))
        except (EOFError, KeyboardInterrupt):
            output("")
            return
        if not chat.handle(line):
            return
