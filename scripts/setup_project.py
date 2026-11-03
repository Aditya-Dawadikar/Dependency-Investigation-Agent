"""Set up the project so that the only step left is asking questions or running the evaluations.

Safe to repeat. An existing .env password is kept, because Neo4j stores the password it
first started with.

By default the agent uses only qwen3:8b on a local Ollama, even if a Gemini key is present.
Gemini is used only with --gemini.

Usage:
    uv run python scripts/setup_project.py           Neo4j, the graph, the dependencies, and Ollama
    uv run python scripts/setup_project.py --gemini  Gemini as the model, with Ollama as the fallback.
                                                     Needs GEMINI_API_KEY in .env.
    uv run python scripts/setup_project.py --no-llm  Skip Ollama, for machines without an NVIDIA GPU

Uses only the standard library, so it also runs before the dependencies are installed.
"""

import argparse
import re
import secrets
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
ENV_EXAMPLE = ROOT / ".env.example"
PLACEHOLDER = "change-me-to-at-least-8-characters"
DEFAULT_MODEL = "qwen3:8b"
GEMINI_MODEL = "gemini-3.5-flash"
OLLAMA_WAIT_SECONDS = 60


def _step(title: str) -> None:
    print(f"\n==> {title}", flush=True)


def _run(*command: str, hint: str = "") -> None:
    """Run a command in the repository root, and stop the setup if it fails."""
    if subprocess.run(command, cwd=ROOT).returncode != 0:
        message = f"Setup failed at: {' '.join(command)}"
        raise SystemExit(f"{message}\n{hint}" if hint else message)


def _check_tools() -> None:
    missing = [tool for tool in ("uv", "docker") if shutil.which(tool) is None]
    if missing:
        raise SystemExit(f"Install these first: {', '.join(missing)}")
    running = subprocess.run(["docker", "info"], capture_output=True)
    if running.returncode != 0:
        raise SystemExit("Docker is not running. Start it and try again.")


def _get(text: str, key: str) -> str:
    match = re.search(rf"^{key}=(.*)$", text, re.MULTILINE)
    return match.group(1).strip() if match else ""


def _set(text: str, key: str, value: str) -> str:
    if re.search(rf"^{key}=", text, re.MULTILINE):
        return re.sub(rf"^{key}=.*$", f"{key}={value}", text, flags=re.MULTILINE)
    return f"{text.rstrip()}\n{key}={value}\n"


def _prepare_env(provider: str, model: str) -> str:
    """Create .env if needed, then set the model.

    provider is "ollama" (the default), "gemini" (Ollama as the fallback), or "none".

    Returns:
        A description of the model the agent will use.
    """
    created = not ENV_FILE.exists()
    text = ENV_EXAMPLE.read_text(encoding="utf-8") if created else ENV_FILE.read_text(encoding="utf-8")
    if PLACEHOLDER in text:
        text = text.replace(PLACEHOLDER, secrets.token_urlsafe(18))
        print("Generated a Neo4j password.")
    if provider == "gemini":
        if not _get(text, "GEMINI_API_KEY"):
            raise SystemExit("--gemini needs GEMINI_API_KEY in .env. Set it and run this setup again.")
        text = _set(text, "LLM_PROVIDER", "gemini")
        text = _set(text, "LLM_MODEL", GEMINI_MODEL)
        text = _set(text, "OLLAMA_MODEL", model)
        chosen = f"Gemini ({GEMINI_MODEL}), with {model} on Ollama as the fallback"
    elif provider == "ollama":
        text = _set(text, "LLM_PROVIDER", "ollama")
        text = _set(text, "LLM_MODEL", model)
        text = _set(text, "OLLAMA_MODEL", "")
        chosen = f"{model} on Ollama, running locally"
    else:
        text = _set(text, "LLM_PROVIDER", "none")
        text = _set(text, "OLLAMA_MODEL", "")
        chosen = "none, rule-based answers"
    ENV_FILE.write_text(text, encoding="utf-8")
    print(f"{'Wrote' if created else 'Updated'} .env. Model: {chosen}.")
    if len(_get(text, "NEO4J_PASSWORD")) < 8:
        raise SystemExit("NEO4J_PASSWORD in .env must have at least 8 characters.")
    return chosen


def _start_model(model: str) -> None:
    """Start Ollama, wait until it answers, and download the model."""
    _run(
        "docker", "compose", "--profile", "llm", "up", "-d", "ollama",
        hint="Ollama needs an NVIDIA GPU available to Docker. Use --no-llm to skip it.",
    )
    deadline = time.monotonic() + OLLAMA_WAIT_SECONDS
    ready = ["docker", "compose", "exec", "-T", "ollama", "ollama", "list"]
    while subprocess.run(ready, cwd=ROOT, capture_output=True).returncode != 0:
        if time.monotonic() > deadline:
            raise SystemExit(f"Ollama did not start within {OLLAMA_WAIT_SECONDS} seconds.")
        time.sleep(2)
    _run("docker", "compose", "exec", "-T", "ollama", "ollama", "pull", model)


def main() -> None:
    """Run every setup step in order."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--gemini", action="store_true", help="Use Gemini, with Ollama as the fallback. Needs GEMINI_API_KEY in .env.")
    choice.add_argument("--no-llm", action="store_true", help="Skip Ollama, for machines without an NVIDIA GPU")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Ollama model to download")
    args = parser.parse_args()

    _step("Checking prerequisites")
    _check_tools()

    _step("Preparing .env")
    provider = "gemini" if args.gemini else "none" if args.no_llm else "ollama"
    chosen = _prepare_env(provider, args.model)

    _step("Installing dependencies")
    _run("uv", "sync")

    _step("Starting Neo4j")
    _run("docker", "compose", "up", "-d", "--wait", "neo4j")

    _step("Loading the fixed inputs")
    _run(
        "uv", "run", "depgraph", "ingest", "all",
        hint="If this is an authentication error, .env does not match the password in the neo4j_data volume.",
    )

    _step("Validating the graph")
    _run("uv", "run", "depgraph", "validate")

    if not args.no_llm:
        _step(f"Starting Ollama with {args.model}. The first download is about 5.2 GB.")
        _start_model(args.model)

    print(f"\nSetup complete. Model: {chosen}.")
    print("\n    uv run depgraph chat     Ask questions")
    print("    uv run depgraph eval     Run the evaluations. Slow with a model: read the README first.")


if __name__ == "__main__":
    main()
