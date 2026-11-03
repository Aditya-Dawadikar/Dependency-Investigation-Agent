"""Runtime settings from the environment and an optional .env file."""

import os
from dataclasses import dataclass, field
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
    """Connection settings for Neo4j, and limits for the agent.

    intent_router is "llm" or "rules". It defaults to "rules" here so that code building
    Settings directly, such as tests, makes no routing calls. load_settings defaults to "llm".

    agent_variant selects the agent version: "routed" (the default), or the ablation versions
    "v1", "v2", and "v3". See depgraph/agent/variants.py.

    "plan_execute" and "react" are the competing designs of docs/10-plan-execute-vs-react.md.
    Both read only the data a question needs. scan_budget_rows and scan_max_calls bound one
    question's retrieval: past either, the agent asks for approval before reading more.
    react_max_rounds and react_max_calls are ReAct's backstop caps; its own stop rules
    should end the loop first.

    debug writes every stage of a run to a file in runs/debug/ as it happens: what each model
    call is sent and returns, each tool call and its data. Set AGENT_DEBUG=1 or pass ask --debug.
    """
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    llm_provider: str = "none"
    llm_model: str = ""
    ollama_url: str = "http://127.0.0.1:11435"
    llm_timeout_seconds: int = 120
    llm_seed: int = 42
    llm_context: int = 8192
    max_tool_rounds: int = 4
    max_tool_calls: int = 12
    max_repair_attempts: int = 1
    default_snapshot: str | None = None
    ollama_model: str = ""
    intent_router: str = "rules"
    agent_variant: str = "routed"
    scan_budget_rows: int = 200
    scan_max_calls: int = 40
    react_max_rounds: int = 6
    react_max_calls: int = 20
    debug: bool = False
    gemini_api_key: str = field(default="", repr=False)


def load_settings(env_file: Path = Path(".env")) -> Settings:
    """Load settings, with environment variables taking priority over the .env file.

    Raises:
        SystemExit: If NEO4J_PASSWORD is not set.
    """
    values = {**_read_env_file(env_file), **os.environ}
    password = values.get("NEO4J_PASSWORD")
    if not password:
        raise SystemExit("NEO4J_PASSWORD is not set. Copy .env.example to .env and set it.")
    if values.get("INTENT_ROUTER", "llm") not in {"llm", "rules"}:
        raise SystemExit("INTENT_ROUTER must be llm or rules.")
    if values.get("AGENT_VARIANT", "routed") not in {"routed", "v1", "v2", "v3", "plan_execute", "react"}:
        raise SystemExit("AGENT_VARIANT must be routed, v1, v2, v3, plan_execute, or react.")
    return Settings(
        neo4j_uri=values.get("NEO4J_URI", "bolt://127.0.0.1:7687"),
        neo4j_user=values.get("NEO4J_USER", "neo4j"),
        neo4j_password=password,
        llm_provider=values.get("LLM_PROVIDER", "none"),
        llm_model=values.get("LLM_MODEL", ""),
        ollama_url=values.get("OLLAMA_URL", "http://127.0.0.1:11435"),
        llm_timeout_seconds=int(values.get("LLM_TIMEOUT_SECONDS", 120)),
        llm_seed=int(values.get("LLM_SEED", 42)),
        llm_context=int(values.get("LLM_CONTEXT", 8192)),
        max_tool_rounds=int(values.get("MAX_TOOL_ROUNDS", 4)),
        max_tool_calls=int(values.get("MAX_TOOL_CALLS", 12)),
        max_repair_attempts=int(values.get("MAX_REPAIR_ATTEMPTS", 1)),
        default_snapshot=values.get("DEFAULT_SNAPSHOT") or None,
        ollama_model=values.get("OLLAMA_MODEL", ""),
        intent_router=values.get("INTENT_ROUTER", "llm"),
        agent_variant=values.get("AGENT_VARIANT", "routed"),
        scan_budget_rows=int(values.get("SCAN_BUDGET_ROWS", 200)),
        scan_max_calls=int(values.get("SCAN_MAX_CALLS", 40)),
        react_max_rounds=int(values.get("REACT_MAX_ROUNDS", 6)),
        react_max_calls=int(values.get("REACT_MAX_CALLS", 20)),
        debug=values.get("AGENT_DEBUG", "").lower() in {"1", "true", "yes"},
        gemini_api_key=values.get("GEMINI_API_KEY", ""),
    )
