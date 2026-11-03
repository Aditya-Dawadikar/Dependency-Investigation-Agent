"""Session memory for chat: rules turn a follow-up into a question that stands alone.

Each turn still runs through the stateless agent, so facts always come from the graph. The
session keeps questions and subjects only. It never keeps answers, so a wrong sentence or
injected advisory text cannot carry into a later turn. See docs/08-context-and-memory.md.
"""

import re
from dataclasses import dataclass, field
from typing import Any

from depgraph.agent.router import HYPOTHETICAL, SUPPORTED, route_question
from depgraph.agent.scope import (
    CONTEXT_TURNS,
    REGISTER_LIMIT,
    ConversationContext,
    KnownEntity,
    entities_from_results,
)

_VERSION = r"\d+\.\d+\.\d+(?:[-+][\w.]+)?"
_VERSION_RE = re.compile(rf"\b{_VERSION}\b")
_NAMED = re.compile(
    rf"\b(?P<name>lodash|marked|underscore)\b(?:[ @](?P<version>{_VERSION}))?", re.IGNORECASE
)
_ADVISORY = re.compile(r"\b(?:GHSA(?:-[a-z0-9]{4}){3}|CVE-\d{4}-\d{4,})\b", re.IGNORECASE)
_INSTALL_PATH = re.compile(r"node_modules/[^\s\"'\]\),;?]+")
_REFERENCE = re.compile(r"\b(?:it|(?:that|this) (?:one|package|copy|advisory))\b", re.IGNORECASE)
_WHAT_ABOUT = re.compile(r"^\s*(?:and\s+)?(?:what|how)\s+about\s+(?:the\s+)?(?P<subject>.+?)\s*[?.!]*\s*$", re.IGNORECASE)
_SCENARIO = re.compile(r"\b(?:in|under|with) (?:that|this|the) (?:scenario|simulation|what[- ]if)\b", re.IGNORECASE)
_OPTION = re.compile(r"^- (?P<path>\S+) \((?P<version>[^)]+)\)$", re.MULTILINE)
_COPIES_OF = re.compile(r"copies of (?P<name>.+?)\. Which one should (?P<action>I trace|change)\?")
_VERSION_FOR = re.compile(r"Which version should the simulation use for (?P<path>\S+)\?")
_FOLLOWUP = re.compile(
    r"\b(why|how come|explain|what does (that|it|this) mean|mean(s|ing)?|simpl\w*|plain (english|language)|elaborate|"
    r"more detail\w*|clarify|tell me more|go on|are you sure|summari[sz]e|tl;?dr|what should (i|we)|so what)\b",
    re.IGNORECASE,
)
_NOT_FOLLOWED = {"clarify", "unsupported", "error", None}
_ASK_TARGET = "Which installed copy should change, and to which version?"
_ORDINALS = {"first": 0, "second": 1, "third": 2, "fourth": 3, "fifth": 4}
_FILLER = {"the", "one", "copy", "under", "in", "at", "from", "via", "that", "this", "use", "please"}

CHAT_MEMORY = 6
SCENARIO_REPLY = (
    "Each simulation stands alone, and later answers use the real graph. "
    'Ask the full what-if again, for example: "What if top-level Lodash were 4.17.21 and which copies keep findings?"'
)


@dataclass(frozen=True)
class Subject:
    """Something a later turn can refer to."""
    name: str
    version: str | None = None

    def label(self, hypothetical: bool = False) -> str:
        """Return the text for a question. A what-if must not read the old version as the new one."""
        return f"{self.name} {self.version}" if self.version and not hypothetical else self.name


@dataclass(frozen=True)
class Resolution:
    """What to do with one typed line: run a question, or reply without running the agent."""
    question: str | None = None
    reply: str | None = None
    rewritten: bool = False
    followup: str | None = None
    chat: bool = False


@dataclass(frozen=True)
class Turn:
    """One finished turn. Answers are deliberately not stored."""
    asked: str
    resolved: str
    intent: str | None
    answer_mode: str | None


def find_subjects(text: str, packages: tuple[str, ...] = ()) -> list[Subject]:
    """Extract subjects from a question by rules, with any package names the router found."""
    found = [Subject(match.group("name").lower(), match.group("version")) for match in _NAMED.finditer(text)]
    known = {subject.name for subject in found}
    found += [Subject(name) for name in packages if name and name.lower() not in known]
    known |= {subject.name for subject in found}
    found += [Subject(match.group(0).upper()) for match in _ADVISORY.finditer(text)]
    if not found:
        found += [Subject(match.group(0)) for match in _INSTALL_PATH.finditer(text)]
    return list(dict.fromkeys(found))


@dataclass
class Session:
    """The memory of one chat. It lasts until the shell closes or the user starts over.

    For agents that interpret the conversation themselves (plan_execute and react), the
    session also keeps a register of entities from earlier tool results, and passes a
    reference it cannot resolve to the agent instead of asking. The register holds tool
    data only, never answers.
    """
    turns: list[Turn] = field(default_factory=list)
    subjects: list[Subject] = field(default_factory=list)
    pending: tuple[str, str] | None = None
    chatter: list[tuple[str, str]] = field(default_factory=list)
    defer_references: bool = False
    register: list[KnownEntity] = field(default_factory=list)
    pending_approval: Any = None

    def reset(self) -> None:
        """Forget everything."""
        self.turns.clear()
        self.subjects.clear()
        self.chatter.clear()
        self.register.clear()
        self.pending = None
        self.pending_approval = None

    def context(self) -> ConversationContext:
        """The conversation for the interpreter: earlier questions, known entities, and an open question."""
        asked = self.pending[1] if self.pending else None
        return ConversationContext(
            [(turn.asked, turn.resolved) for turn in self.turns[-CONTEXT_TURNS:]],
            self.register[-REGISTER_LIMIT:],
            asked,
        )

    def resolve(self, text: str) -> Resolution:
        """Turn a typed line into a question that stands alone, or a reply.

        A reference that cannot be resolved gets a question back, and is never guessed.
        """
        if _SCENARIO.search(text):
            return Resolution(reply=SCENARIO_REPLY)
        answered = self._answer_pending(text)
        if answered:
            return answered
        about = _WHAT_ABOUT.match(text)
        if about and self.turns:
            swapped = self._swap_subject(about.group("subject"))
            if swapped:
                return Resolution(question=swapped, rewritten=True)
        if _is_conversation(text):
            return self._converse(text)
        if find_subjects(text) or not _REFERENCE.search(text):
            return Resolution(question=text)
        if self.defer_references and not self.subjects:
            # No named subject, but the register may hold one from an earlier result, such
            # as a parent. The agent reads it, and asks if it cannot tell. Two named
            # subjects are a plain ambiguity, so the question below is asked as before.
            return Resolution(question=text)
        if not self.subjects:
            return Resolution(reply='I do not know what that refers to yet. Please name the package or advisory.')
        if len(self.subjects) > 1:
            names = ", ".join(subject.label() for subject in self.subjects)
            return Resolution(reply=f"Which do you mean: {names}?")
        label = self.subjects[0].label(bool(HYPOTHETICAL.search(text)))
        return Resolution(question=_REFERENCE.sub(lambda _: label, text), rewritten=True)

    def _converse(self, text: str) -> Resolution:
        """Tie a follow-up to the last answered question. Anything else is small talk."""
        if _FOLLOWUP.search(text) and self.turns and self.turns[-1].answer_mode not in _NOT_FOLLOWED:
            return Resolution(question=self.turns[-1].resolved, followup=text)
        return Resolution(chat=True)

    def remember_chat(self, said: str, reply: str) -> None:
        """Keep recent small talk, which holds no investigation facts."""
        self.chatter = [*self.chatter, (said, reply)][-CHAT_MEMORY:]

    def _answer_pending(self, text: str) -> Resolution | None:
        """Use a line as the reply to the last clarifying question, if it fits that question."""
        if self.pending is None:
            return None
        question, asked = self.pending
        version = _VERSION_RE.search(text)
        path = _INSTALL_PATH.search(text)
        target = _VERSION_FOR.search(asked)
        if target and version:
            return Resolution(question=f"What if {target.group('path')} were {version.group(0)}?", rewritten=True)
        if asked == _ASK_TARGET and path and version:
            return Resolution(question=f"What if {path.group(0)} were {version.group(0)}?", rewritten=True)
        copies = _COPIES_OF.search(asked)
        if copies is None:
            return None
        matches = _pick(text, [(item.group("path"), item.group("version")) for item in _OPTION.finditer(asked)])
        if len(matches) > 1:
            return Resolution(reply="That matches more than one copy. Please give the install path.")
        if not matches:
            return None
        chosen_path, chosen_version = matches[0]
        if copies.group("action") == "I trace":
            return Resolution(question=f"How does {copies.group('name')} {chosen_version} get in?", rewritten=True)
        new_version = _VERSION_RE.search(question)
        change = f"were {new_version.group(0)}" if new_version else "changed"
        return Resolution(question=f"What if {chosen_path} {change}?", rewritten=True)

    def _swap_subject(self, subject: str) -> str | None:
        """Repeat the last question about a new subject. None if the question names no subject."""
        previous = self.turns[-1].resolved
        version = _VERSION_RE.fullmatch(subject)
        if version:
            found = _VERSION_RE.findall(previous)
            return previous.replace(found[-1], subject) if found else None
        if len(self.subjects) != 1:
            return None
        current = self.subjects[0]
        for label in (current.label(), current.name):
            pattern = re.compile(re.escape(label), re.IGNORECASE)
            if pattern.search(previous):
                return pattern.sub(lambda _: subject, previous)
        return None

    def record(self, asked: str, resolved: str, state: dict[str, Any]) -> None:
        """Remember a finished turn. A turn with no subject keeps the earlier subject in focus."""
        route = state.get("route")
        mode = state.get("answer_mode")
        self.turns.append(Turn(asked, resolved, route.intent if route else None, mode))
        subjects = find_subjects(resolved, route.packages if route else ())
        if subjects:
            self.subjects = subjects
        self.pending = (resolved, route.reply) if mode == "clarify" and route and route.reply else None
        self.pending_approval = state.get("pending_approval") if mode == "approval_required" else None
        if self.defer_references:
            known = set(self.register)
            self.register += [item for item in entities_from_results(state.get("results") or [], len(self.turns))
                              if item not in known]


def _is_conversation(text: str) -> bool:
    """Return True for lines the router only answers with its list of topics.

    Other out-of-scope replies, such as refusing to share credentials, stay as they are.
    """
    route = route_question(text)
    return route.intent == "out_of_scope" and route.reply == SUPPORTED


def _pick(text: str, options: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Match a reply to listed copies by path, version, position, or a distinctive word."""
    path = _INSTALL_PATH.search(text)
    if path:
        return [option for option in options if option[0] == path.group(0)]
    version = _VERSION_RE.search(text)
    if version:
        return [option for option in options if option[1] == version.group(0)]
    words = [word for word in re.findall(r"[\w@-]+", text.lower()) if word not in _FILLER]
    positions = [_ORDINALS[word] for word in words if word in _ORDINALS]
    if positions:
        return [options[positions[0]]] if positions[0] < len(options) else []
    return [option for option in options if words and all(word in option[0].lower().split("/") for word in words)]
