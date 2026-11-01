"""Set up the project so that the only step left is running the evaluations.

Safe to repeat. An existing .env password is kept, because Neo4j stores the password it
first started with.

Usage:
    uv run python scripts/setup_project.py              Set up everything, including the model
    uv run python scripts/setup_project.py --no-llm     Skip the Ollama fallback, for machines without a GPU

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


def _prepare_env() -> None:
    """Create .env if needed, and replace the placeholder password with a random one."""
    if ENV_FILE.exists():
        text = ENV_FILE.read_text(encoding="utf-8")
    else:
        text = ENV_EXAMPLE.read_text(encoding="utf-8")
    if PLACEHOLDER in text or not ENV_FILE.exists():
        ENV_FILE.write_text(text.replace(PLACEHOLDER, secrets.token_urlsafe(18)), encoding="utf-8")
        print("Wrote .env with a generated Neo4j password.")
    else:
        print("Kept the existing .env.")
    match = re.search(r"^NEO4J_PASSWORD=(.*)$", ENV_FILE.read_text(encoding="utf-8"), re.MULTILINE)
    if match is None or len(match.group(1).strip()) < 8:
        raise SystemExit("NEO4J_PASSWORD in .env must have at least 8 characters.")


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
    parser.add_argument("--no-llm", action="store_true", help="Skip Ollama, the fallback model")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Fallback model to download")
    args = parser.parse_args()

    _step("Checking prerequisites")
    _check_tools()

    _step("Preparing .env")
    _prepare_env()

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
        _step(f"Starting the fallback, Ollama with {args.model}")
        _start_model(args.model)

    print("\nSetup complete. Run the evaluations:\n")
    print("    uv run depgraph eval")
    print("    uv run python scripts/run_evals.py --runs 3")
    if not re.search(r"^GEMINI_API_KEY=[ \t]*\S", ENV_FILE.read_text(encoding="utf-8"), re.MULTILINE):
        print("\nSet GEMINI_API_KEY in .env first. Gemini is the primary model.")


if __name__ == "__main__":
    main()
