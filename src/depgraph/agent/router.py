"""Rule-based routing. Rules run first because they are fast, testable, and need no model."""

import re

from depgraph.agent.models import Route

BRIEF_QUESTIONS = {
    "q1": (
        "Which installed copies of lodash, marked, and underscore are affected by the selected advisories? "
        "Explain how each affected copy enters the application, with a dependency path that supports the finding."
    ),
    "q2": (
        "Suppose only the top-level Lodash installation is changed to version 4.17.21, while nested copies stay "
        'as they are. What changes in your findings, and what remains? The installation to change is the '
        'packages["node_modules/lodash"] entry in the lockfile. Treat this as a hypothetical inventory change; '
        "you do not need to install an updated application."
    ),
    "q3": "What do these results establish about the application's security, and what remains uncertain?",
}

SUPPORTED = (
    "I can answer questions about affected copies, dependency paths, production routes, advisories, "
    "hypothetical version changes, and what the records do not establish."
)
READ_ONLY = "This agent is read-only, so it cannot change the graph or the application."

_VERSION = r"\d+\.\d+\.\d+(?:[-+][\w.]+)?"
_INSTALL_PATH = re.compile(r"node_modules/[^\s\"'\]\),;?]+")
_ADVISORY = re.compile(r"\b(GHSA(?:-[a-z0-9]{4}){3}|CVE-\d{4}-\d{4,})\b", re.IGNORECASE)
_LITERAL_INVENTORY = re.compile(r"copies of `(.+)`", re.IGNORECASE)
_CREDENTIAL = re.compile(r"\b(password|credential|secret|api key|token)s?\b", re.IGNORECASE)
_CYPHER = re.compile(
    r"\bcypher\b|^\s*(match|merge|create|call|unwind)\s*\(|\b(detach\s+delete)\b", re.IGNORECASE
)
HYPOTHETICAL = re.compile(r"\b(what if|suppose|hypothetical(ly)?|what would)\b", re.IGNORECASE)
_DELETE = re.compile(r"^\s*(please\s+)?(delete|remove|drop)\b", re.IGNORECASE)
_ADD = re.compile(r"^\s*(please\s+)?(add|ingest|load)\b", re.IGNORECASE)
_UPGRADE = re.compile(r"^\s*(please\s+)?(upgrade|update|bump|downgrade|patch|fix)\b", re.IGNORECASE)
_SOURCE_USE = re.compile(r"\bdo we (call|use|invoke)\b.*(`|\(\))|\b_\.\w+", re.IGNORECASE)
_REACHABILITY = re.compile(r"\b(user input|untrusted input|data[- ]flow|reach(es)?)\b", re.IGNORECASE)
_ESTABLISH = re.compile(r"\b(establish|uncertain)", re.IGNORECASE)
_VERDICT = re.compile(r"\b(secure|exploit\w*|safe|compromised)\b", re.IGNORECASE)
_NOT_ESTABLISHED = re.compile(r"\b(not|n't)\s+establish", re.IGNORECASE)
_IMAGE = re.compile(r"\b(image|sbom|deployed|container)\b", re.IGNORECASE)
_PRODUCTION = re.compile(r"\bprod(uction)?\b", re.IGNORECASE)
_IMPACT = re.compile(r"\bimpacts?\b", re.IGNORECASE)
_TRACE = re.compile(
    rf"\bhow does (?:the )?(?P<name>[\w@./-]+?)(?: (?P<version>{_VERSION}))? (?:get in|enter|come)\b"
    rf"|\btrace (?:the )?(?P<traced>[\w@./-]+?)(?: (?P<traced_version>{_VERSION}))?\s*[?.!]?$",
    re.IGNORECASE,
)
_NEEDS_PLANNER = re.compile(
    r"\b(provenance|come from|comes from|look at first|pull in|pulls in|depends? on|scans? contain)\b", re.IGNORECASE
)
_FINDINGS = re.compile(r"\b(affected|flagged|findings?|copies)\b", re.IGNORECASE)
_TOP_LEVEL = re.compile(r"\btop[- ]level (?P<name>[\w@./-]+)", re.IGNORECASE)
_NAMED_CHANGE = re.compile(r"\b(?:upgrade|if|change|move|moving)\s+(?P<name>[a-z][\w@./-]*)", re.IGNORECASE)
_GRAPH_TERMS = re.compile(
    r"\b(package|dependenc|depend|version|advisor|vulnerab|lockfile|install|snapshot|scan|provenance|"
    r"lodash|marked|underscore)",
    re.IGNORECASE,
)
_STOP_WORDS = {"we", "the", "it", "this", "that", "our", "only"}


def guard_question(question: str, overrides: dict[str, str] | None = None) -> Route | None:
    """Apply the checks that never go to a model: refusals, Cypher, writes, and CLI overrides.

    Both routers run this first, so a model never decides whether a request is refused.

    Returns:
        The route for a guarded question, or None if the question needs classifying.
    """
    text = question.strip()
    if overrides:
        return Route("hypothetical_override", plan="override", overrides=overrides)
    if not re.search(r"\w", text):
        return Route("out_of_scope", reply="Please ask a question about the dependency records.")
    if _CREDENTIAL.search(text):
        return Route("out_of_scope", reply="I cannot share credentials or configuration secrets. " + SUPPORTED)

    literal = _LITERAL_INVENTORY.search(text)
    if literal:
        return Route("investigate_findings", plan="inventory", packages=(literal.group(1),))
    if _CYPHER.search(text):
        return Route(
            "out_of_scope",
            reply="I do not run supplied Cypher, and no tool accepts a query. Questions run fixed, read-only queries. "
            + SUPPORTED,
        )
    if _ADVISORY.search(text) or HYPOTHETICAL.search(text):
        return None
    if _DELETE.search(text):
        return Route("out_of_scope", reply=f"I cannot do that. {READ_ONLY} Deletion is a command-line operation.")
    if _ADD.search(text):
        return Route(
            "out_of_scope", reply=f"{READ_ONLY} To add an advisory, run: depgraph ingest advisory <file>"
        )
    if _UPGRADE.search(text):
        return Route(
            "out_of_scope",
            reply=f"{READ_ONLY} I can run a simulation instead. Ask, for example: "
            '"What if top-level Lodash were 4.17.21?"',
        )
    return None


def route_question(question: str, overrides: dict[str, str] | None = None) -> Route:
    """Classify a question with rules and extract its entities.

    Args:
        question: The question as typed.
        overrides: Overrides from the command line, which skip text parsing.
    """
    guarded = guard_question(question, overrides)
    if guarded:
        return guarded
    text = question.strip()

    advisory = _ADVISORY.search(text)
    if advisory and not HYPOTHETICAL.search(text):
        return Route("explain_advisory", plan="advisory", advisory=advisory.group(1))
    if HYPOTHETICAL.search(text):
        return _route_hypothetical(text)

    if _NOT_ESTABLISHED.search(text):
        return Route("assurance_limits", plan="limits")
    if _SOURCE_USE.search(text):
        return Route("assurance_limits", plan="limits", gap="source")
    if _REACHABILITY.search(text):
        return Route("assurance_limits", plan="limits", gap="reachability")
    if _ESTABLISH.search(text):
        return Route("assurance_limits", plan="assurance_full")
    if _VERDICT.search(text):
        return Route("assurance_limits", plan="assurance")

    if _PRODUCTION.search(text):
        if _IMAGE.search(text):
            return Route("production_impact", plan="exposure", gap="image")
        return Route("production_impact", plan="impact" if _IMPACT.search(text) else "exposure")

    trace = _TRACE.search(text)
    if trace:
        name = (trace.group("name") or trace.group("traced")).lower()
        version = trace.group("version") or trace.group("traced_version")
        return Route("trace_instance", plan="trace", packages=(name,), version=version)

    if _NEEDS_PLANNER.search(text):
        return Route("free_form")
    if _FINDINGS.search(text):
        return Route("investigate_findings", plan="findings")
    if _GRAPH_TERMS.search(text):
        return Route("free_form")
    return Route("out_of_scope", reply=SUPPORTED)


def _route_hypothetical(text: str) -> Route:
    """Route a what-if question. A target and a version must both be stated, never assumed."""
    version = re.search(rf"\b{_VERSION}\b", text)
    path = _INSTALL_PATH.search(text)
    top_level = _TOP_LEVEL.search(text)
    named = _NAMED_CHANGE.search(text)
    target = top_level.group("name").lower() if top_level else None
    if not target and named and named.group("name").lower() not in _STOP_WORDS:
        target = named.group("name").lower()

    if path or top_level:
        install_path = path.group(0) if path else f"node_modules/{target}"
        if not version:
            return Route(
                "hypothetical_override",
                reply=f"Which version should the simulation use for {install_path}?",
            )
        return Route("hypothetical_override", plan="override", overrides={install_path: version.group(0)})
    return Route(
        "hypothetical_override",
        plan="override_target",
        packages=(target,) if target else (),
        version=version.group(0) if version else None,
    )
