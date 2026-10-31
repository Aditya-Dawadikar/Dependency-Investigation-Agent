"""Rule-based checks on a model draft. Each failure names a category that repair can use."""

import re
from collections.abc import Mapping, Sequence, Set

from depgraph.agent.models import Card, ExplanationDraft, Intent, Issue, Sentence
from depgraph.tools.schemas import Evidence

_NEGATION = re.compile(r"\b(not|no|never|cannot|without|neither|nor)\b|n't\b", re.IGNORECASE)
_BANNED = re.compile(
    r"\b(?:is|are|was|were)\s+(?:not\s+)?(?:exploitable|compromised|safe|secure|unaffected|vulnerable)\b"
    r"|\bcan be exploited\b|\bis not vulnerable\b|\bno vulnerabilities\b|\bfully patched\b|\bno risk\b",
    re.IGNORECASE,
)
_DONE_CHANGE = re.compile(
    r"\b(?:has|have) been (?:upgraded|updated|changed|fixed|patched)\b|\b(?:was|were) (?:upgraded|updated|fixed|patched)\b",
    re.IGNORECASE,
)
_PRODUCTION_CLAIM = re.compile(r"\bproduction (?:dependency|route|path|copy)\b|\bin production\b", re.IGNORECASE)
_VERSION = re.compile(r"\b\d+\.\d+\.\d+(?:[-+][\w.]+)?\b")
_ADVISORY = re.compile(r"\b(?:GHSA(?:-[a-z0-9]{4}){3}|CVE-\d{4}-\d{4,})\b", re.IGNORECASE)
_INSTALL_PATH = re.compile(r"node_modules/[\w@./-]*[\w-]")
_PACKAGE_AT_VERSION = re.compile(r"(?<![\w/-])(@?[a-z][\w./-]*)@\d", re.IGNORECASE)
_BACKTICKED = re.compile(r"`([@a-z][\w./-]*)`", re.IGNORECASE)
_NUMBER = re.compile(r"(?<![\w.@/-])\d+(?:\.\d+)?(?![\w@/-]|\.\d)")
_REQUIRES_UNCERTAINTY = {"assurance_limits", "production_impact", "hypothetical_override"}
_EVIDENCE_LABEL = re.compile(r"\bE\d+\b")
_DEV_ONLY = re.compile(r"\bdev[- ]only\b", re.IGNORECASE)
_VERSIONED_COPY = re.compile(r"(?<![\w/-])(@?[a-z][\w./-]*)@(\d[\w.+-]*)", re.IGNORECASE)
_WEAKNESS = re.compile(
    r"\b(path traversal|prototype pollution|denial[- ]of[- ]service|redos|command injection|code injection|"
    r"sql injection|code execution|remote code|arbitrary code|cross[- ]site scripting|xss|sanitization bypass)\b",
    re.IGNORECASE,
)
_COPY_CLAIM = re.compile(r"^(?P<name>@?[^@\s]+)@(?P<version>\S+) at ")


def is_negated(text: str, position: int) -> bool:
    """Return True if a negation comes earlier in the same sentence."""
    sentence_start = max(text.rfind(mark, 0, position) for mark in ".!?\n") + 1
    return bool(_NEGATION.search(text[sentence_start:position]))


def _banned_claims(text: str) -> list[str]:
    """Return unqualified claims. A negation earlier in the sentence qualifies a claim."""
    return [match.group(0) for match in _BANNED.finditer(text) if not is_negated(text, match.start())]


def _resolve(citation: str, cards: Mapping[str, Card], registry: Mapping[str, Evidence]) -> str | None:
    """Return the text a citation supports, or None if the citation is invented."""
    if citation in cards:
        return cards[citation].evidence.claim
    if citation in registry:
        item = registry[citation]
        return f"{item.claim} {item.value}"
    return None


def _check_grounding(sentence: Sentence, cited: str, facts: str) -> list[Issue]:
    issues = []
    text = sentence.text
    entities = [*_VERSION.findall(text), *_ADVISORY.findall(text), *_INSTALL_PATH.findall(text)]
    issues += [
        Issue("entity not grounded", f"{value!r} is not in the cited evidence.")
        for value in entities
        if value.lower() not in cited.lower()
    ]
    names = [*_PACKAGE_AT_VERSION.findall(text), *_BACKTICKED.findall(text)]
    issues += [
        Issue("package not grounded", f"{name!r} is not in the cited evidence.")
        for name in names
        if name.lower() not in cited.lower()
    ]
    masked = _INSTALL_PATH.sub(" ", _ADVISORY.sub(" ", _VERSION.sub(" ", text)))
    issues += [
        Issue("number not grounded", f"{value} is not in the cited evidence or the facts.")
        for value in _NUMBER.findall(masked)
        if not re.search(rf"(?<![\d.]){re.escape(value)}(?![\d])", f"{cited} {facts}")
    ]
    return issues


def _copy_scopes(cards: Sequence[Card]) -> dict[str, set[str]]:
    """Map each package name and each package@version to its scopes in the evidence."""
    scopes: dict[str, set[str]] = {}
    for card in cards:
        claim = card.evidence.claim
        match = _COPY_CLAIM.match(claim) if card.key.startswith("copy:") else None
        if not match or "no matched advisory" in claim:
            continue
        scope = "dev" if "; dev-only" in claim else "production" if "; production route" in claim else None
        if scope:
            for key in (match.group("name").lower(), f"{match.group('name')}@{match.group('version')}".lower()):
                scopes.setdefault(key, set()).add(scope)
    return scopes


def _check_package_scope(text: str, scopes: Mapping[str, set[str]]) -> list[Issue]:
    """Reject scope wording that contradicts the evidence.

    A sentence that compares scopes must name exact copies, because a bare package name
    cannot show which copy each scope belongs to.
    """
    production = _PRODUCTION_CLAIM.search(text)
    dev_only = _DEV_ONLY.search(text)
    production = production if production and not is_negated(text, production.start()) else None
    dev_only = dev_only if dev_only and not is_negated(text, dev_only.start()) else None
    if not production and not dev_only:
        return []
    copies = [f"{name}@{version.rstrip('.,;')}".lower() for name, version in _VERSIONED_COPY.findall(text)]
    masked = _VERSIONED_COPY.sub(" ", text)
    bare = [name for name in scopes if "@" not in name and re.search(rf"\b{re.escape(name)}\b", masked, re.IGNORECASE)]
    if production and dev_only:
        if bare:
            return [Issue("scope wording", f"Name exact copies when comparing scopes: {text!r}")]
        return []
    wrong = "production" if dev_only else "dev"
    return [
        Issue("scope wording", f"{name} does not have this scope: {text!r}")
        for name in [*copies, *bare]
        if scopes.get(name) == {wrong}
    ]


def _required_labels(intent: Intent, cards: Sequence[Card]) -> dict[str, str]:
    """Return the cards an answer must cite, so a copy cannot be dropped silently."""
    required = {}
    for card in cards:
        if not card.key.startswith("copy:") or "no matched advisory" in card.evidence.claim:
            continue
        if intent == "investigate_findings" or (
            intent == "production_impact" and "; production route" in card.evidence.claim
        ):
            required[card.label] = card.key.removeprefix("copy:")
    return required


def _check_scope(text: str, citations: Sequence[str], cards: Mapping[str, Card], dev_paths: Set[str]) -> bool:
    """Return True if a dev-only copy is described as production."""
    match = _PRODUCTION_CLAIM.search(text)
    if not match or is_negated(text, match.start()):
        return False
    named = set(_INSTALL_PATH.findall(text))
    if named & dev_paths:
        return True
    copies = [cards[item].key.removeprefix("copy:") for item in citations if item in cards and cards[item].key.startswith("copy:")]
    return bool(copies) and all(path in dev_paths for path in copies)


def verify_draft(
    draft: ExplanationDraft,
    intent: Intent,
    cards: Sequence[Card],
    registry: Mapping[str, Evidence],
    facts: str,
    dev_paths: Set[str] = frozenset(),
) -> list[Issue]:
    """Check a draft and return every issue found. An empty list means it passed."""
    by_label = {card.label: card for card in cards}
    issues: list[Issue] = []
    sentences = draft.sentences()
    scopes = _copy_scopes(cards)
    if not sentences:
        issues.append(Issue("schema", "The draft has no sentences."))

    for sentence in sentences:
        text = sentence.text
        if not sentence.evidence_ids:
            issues.append(Issue("citation missing", f"No citation: {text!r}"))
        supported = [_resolve(item, by_label, registry) for item in sentence.evidence_ids]
        issues += [
            Issue("citation does not exist", f"Unknown citation: {item}")
            for item, value in zip(sentence.evidence_ids, supported)
            if value is None
        ]
        cited = " ".join(value for value in supported if value)
        issues += _check_grounding(sentence, cited, facts)
        issues += [
            Issue("claim not grounded", f"{term!r} is not in the cited evidence or the facts.")
            for term in _WEAKNESS.findall(text)
            if term.lower() not in f"{cited} {facts}".lower()
        ]
        if _EVIDENCE_LABEL.search(text):
            issues.append(Issue("label in text", f"Cite labels only in evidence_ids: {text!r}"))
        issues += _check_package_scope(text, scopes)
        issues += [Issue("banned claim", f"Unqualified claim: {claim!r}") for claim in _banned_claims(text)]
        if intent == "hypothetical_override" and _DONE_CHANGE.search(text):
            issues.append(Issue("override wording", f"Describe the change as hypothetical: {text!r}"))
        if _check_scope(text, sentence.evidence_ids, by_label, dev_paths):
            issues.append(Issue("scope wording", f"A dev-only copy is described as production: {text!r}"))

    cited_labels = {item for sentence in sentences for item in sentence.evidence_ids}
    issues += [
        Issue("copy omitted", f"The answer must cover {path} ({label}).")
        for label, path in _required_labels(intent, cards).items()
        if sentences and label not in cited_labels
    ]
    if intent in _REQUIRES_UNCERTAINTY and not draft.uncertainties:
        issues.append(Issue("required limit missing", "State what the records do not establish."))
    return issues
