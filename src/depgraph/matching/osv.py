"""Evaluation of OSV version ranges with npm semantics."""

import nodesemver

MATCHER_VERSION = "1"


def _introduced(value: str) -> str:
    return "0.0.0" if value == "0" else value


def in_range(version: str, events: list[dict]) -> bool:
    """Return whether a version falls inside a list of OSV range events.

    A fixed version is excluded, and a last_affected version is included.

    Raises:
        ValueError: If a version cannot be parsed.
    """
    active_since = None
    for event in events:
        if "introduced" in event:
            active_since = _introduced(event["introduced"])
        elif "fixed" in event and active_since is not None:
            if nodesemver.gte(version, active_since, True) and nodesemver.lt(version, event["fixed"], True):
                return True
            active_since = None
        elif "last_affected" in event and active_since is not None:
            if nodesemver.gte(version, active_since, True) and nodesemver.lte(version, event["last_affected"], True):
                return True
            active_since = None
    return active_since is not None and nodesemver.gte(version, active_since, True)
