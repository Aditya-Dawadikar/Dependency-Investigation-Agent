"""Parsing OSV advisories into advisory records and affected ranges."""

import json
from dataclasses import dataclass
from datetime import datetime

from depgraph.ingest.loader import json_pointer

RANGE_TYPES = {"ECOSYSTEM", "SEMVER"}
EVENT_TYPES = {"introduced", "fixed", "last_affected"}


class UnsupportedAdvisory(ValueError):
    """The advisory uses a form the matcher cannot evaluate."""


@dataclass
class AdvisoryData:
    """One advisory and its affected ranges, ready to store."""
    advisory: dict
    ranges: list[dict]


def _timestamp(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def _rule_text(events: list[dict]) -> str:
    """Format OSV events as a readable rule, such as ">=0 <4.17.21"."""
    rules = []
    start = None
    for event in events:
        if "introduced" in event:
            start = event["introduced"]
        elif "fixed" in event:
            rules.append(f">={start} <{event['fixed']}")
            start = None
        elif "last_affected" in event:
            rules.append(f">={start} <={event['last_affected']}")
            start = None
    if start is not None:
        rules.append(f">={start}")
    return " || ".join(rules)


def _validate(advisory_id: str, entry: dict, range_: dict) -> None:
    """Reject forms that could otherwise be silently treated as not affected."""
    if "versions" in entry:
        raise UnsupportedAdvisory(f"{advisory_id}: explicit versions lists are not supported")
    if range_.get("type") not in RANGE_TYPES:
        raise UnsupportedAdvisory(f"{advisory_id}: unsupported range type {range_.get('type')}")
    for event in range_.get("events", []):
        if not set(event) <= EVENT_TYPES:
            raise UnsupportedAdvisory(f"{advisory_id}: unsupported event {event}")


def parse_advisory(raw: dict, content_sha256: str) -> AdvisoryData:
    """Parse an OSV advisory, creating one range for each entry in affected[].ranges[].

    Raises:
        UnsupportedAdvisory: If a range, event, or versions list is not supported.
    """
    advisory_id = raw["id"]
    ranges = []
    for entry_index, entry in enumerate(raw.get("affected", [])):
        for range_index, range_ in enumerate(entry.get("ranges", [])):
            _validate(advisory_id, entry, range_)
            package = entry["package"]
            events = range_["events"]
            ranges.append(
                {
                    "id": f"{advisory_id}#{entry_index}.{range_index}",
                    "advisory_id": advisory_id,
                    "ecosystem": package["ecosystem"],
                    "package_name": package["name"],
                    "range_type": range_["type"],
                    "events_json": json.dumps(events, separators=(",", ":")),
                    "rule_text": _rule_text(events),
                    "source_pointer": json_pointer("affected", entry_index, "ranges", range_index, "events"),
                }
            )

    database = raw.get("database_specific", {})
    severity = raw.get("severity") or [{}]
    return AdvisoryData(
        advisory={
            "id": advisory_id,
            "aliases": raw.get("aliases", []),
            "summary": raw.get("summary"),
            "details": raw.get("details"),
            "severity_label": database.get("severity"),
            "cvss_vector": severity[0].get("score"),
            "cwe_ids": database.get("cwe_ids", []),
            "published": _timestamp(raw.get("published")),
            "modified": _timestamp(raw.get("modified")),
            "withdrawn": _timestamp(raw.get("withdrawn")),
            "schema_version": raw.get("schema_version"),
            "content_sha256": content_sha256,
        },
        ranges=ranges,
    )
