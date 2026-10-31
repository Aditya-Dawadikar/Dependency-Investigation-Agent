"""Runtime settings from the environment and an optional .env file."""

import os
from dataclasses import dataclass
from pathlib import Path


def _read_env_file(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


@dataclass(frozen=True)
class Settings:
    """Connection settings for Neo4j."""
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str


def load_settings(env_file: Path = Path(".env")) -> Settings:
    """Load settings, with environment variables taking priority over the .env file.

    Raises:
        SystemExit: If NEO4J_PASSWORD is not set.
    """
    values = {**_read_env_file(env_file), **os.environ}
    password = values.get("NEO4J_PASSWORD")
    if not password:
        raise SystemExit("NEO4J_PASSWORD is not set. Copy .env.example to .env and set it.")
    return Settings(
        neo4j_uri=values.get("NEO4J_URI", "bolt://127.0.0.1:7687"),
        neo4j_user=values.get("NEO4J_USER", "neo4j"),
        neo4j_password=password,
    )
