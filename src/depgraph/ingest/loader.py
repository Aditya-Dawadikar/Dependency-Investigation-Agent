"""Reading input files and building source locations."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourceFile:
    """A parsed input file with the hash and size of its original bytes."""
    path: Path
    sha256: str
    bytes: int
    data: dict


def load_json(path: Path) -> SourceFile:
    """Read a JSON file without changing it."""
    # Hash the raw bytes so provenance reflects the actual file.
    raw = path.read_bytes()
    return SourceFile(path, hashlib.sha256(raw).hexdigest(), len(raw), json.loads(raw))


def json_pointer(*parts: str | int) -> str:
    """Build an RFC 6901 JSON Pointer from path segments."""
    tokens = (str(part).replace("~", "~0").replace("/", "~1") for part in parts)
    return "".join(f"/{token}" for token in tokens)
