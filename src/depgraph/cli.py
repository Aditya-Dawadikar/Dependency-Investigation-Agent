"""Command-line entry point for ingestion, saved queries, validation, and the agent."""

import argparse
import json
import os
import sys
from dataclasses import replace
from pathlib import Path

from depgraph.agent.chat import format_trace, run_chat
from depgraph.agent.graph import Agent
from depgraph.agent.llm import ConfigurationError, build_llm
from depgraph.agent.router import BRIEF_QUESTIONS
from depgraph.agent.style import Theme, enable_windows_color, use_color
from depgraph.agent.variants import VARIANTS
from depgraph.config import Settings, load_settings
from depgraph.evaluation import MODES, evaluate
from depgraph.graph.repository import GraphRepository
from depgraph.graph.saved_queries import load_queries, run_query
from depgraph.graph.schema import apply_schema
from depgraph.graph.service import GraphService, GraphUnavailable
from depgraph.ingest.pipeline import ingest_advisory, ingest_manifest, ingest_snapshot
from depgraph.tools.investigation import InvestigationTools

QUERY_DIR = Path("queries")
QUERY_FILES = ("explore.cypher", "validate-invariants.cypher", "validate-nodegoat.cypher")
VALIDATION_FILES = QUERY_FILES[1:]
TRACE_PATH = Path("runs/trace.jsonl")


def _print_results(results) -> None:
    for name, status, warnings in results:
        print(f"{status:<10} {name}")
        for warning in warnings:
            print(f"  warning: {warning}")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="depgraph")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest").add_subparsers(dest="source", required=True)

    all_inputs = ingest.add_parser("all")
    all_inputs.add_argument("--manifest", type=Path, default=Path("inputs/MANIFEST.json"))

    lockfile = ingest.add_parser("lockfile")
    lockfile.add_argument("--lock", type=Path, required=True)
    lockfile.add_argument("--manifest", type=Path, required=True)
    lockfile.add_argument("--label")

    advisory = ingest.add_parser("advisory")
    advisory.add_argument("file", type=Path)
    advisory.add_argument("--force", action="store_true")

    query = commands.add_parser("query").add_subparsers(dest="action", required=True)
    query.add_parser("list")
    query.add_parser("run").add_argument("id")

    commands.add_parser("validate")

    ask = commands.add_parser("ask")
    ask.add_argument("question", help="A question, or q1, q2, or q3 for the brief's questions")
    ask.add_argument("--override", action="append", default=[], metavar="PATH=VERSION")
    ask.add_argument("--trace", action="store_true")
    ask.add_argument("--agent", choices=VARIANTS, help="Agent version. Defaults to AGENT_VARIANT, or routed")
    ask.add_argument(
        "--approve", action="store_true",
        help="plan_execute and react: approve a read over the scan budget instead of stopping to ask",
    )
    ask.add_argument(
        "--debug", action="store_true",
        help="Write every stage to a file in runs/debug/ as it runs: model prompts and replies, tool calls and data",
    )

    commands.add_parser("chat", help="Ask questions in an interactive shell")

    run_eval = commands.add_parser("eval")
    run_eval.add_argument("--mode", action="append", choices=MODES)
    run_eval.add_argument("--judge-model", help="Gemini model that judges live answers")
    run_eval.add_argument("--output", type=Path, default=Path("eval/results/latest.json"))
    return parser


def _saved_queries(files: tuple[str, ...]):
    return [query for name in files for query in load_queries(QUERY_DIR / name)]


def _list_queries() -> None:
    for query in _saved_queries(QUERY_FILES):
        print(f"{query.id}  {query.title}")


def _run_saved_query(service: GraphService, query_id: str) -> None:
    matches = [query for query in _saved_queries(QUERY_FILES) if query.id == query_id.upper()]
    if not matches:
        raise SystemExit(f"Unknown query: {query_id}. Run: depgraph query list")
    for row in run_query(service, matches[0]):
        print(json.dumps(row, default=str))


def _validate(service: GraphService) -> None:
    """Run every validation query and exit with status 1 if any check fails."""
    failures = 0
    queries = _saved_queries(VALIDATION_FILES)
    for query in queries:
        rows = run_query(service, query)
        passed = len(rows) == 1 and rows[0]["passed"] is True
        failures += not passed
        print(f"{'PASS' if passed else 'FAIL'}  {query.id}  {query.title}")
        if not passed:
            print(f"      {rows}")
    print(f"{len(queries) - failures} of {len(queries)} checks passed")
    if failures:
        raise SystemExit(1)


def _ingest(service: GraphService, args: argparse.Namespace) -> None:
    apply_schema(service)
    if args.source == "all":
        _print_results(ingest_manifest(service, args.manifest))
    elif args.source == "lockfile":
        _print_results([ingest_snapshot(service, args.lock, args.manifest, args.label)])
    else:
        _print_results([ingest_advisory(service, args.file, force=args.force)])


def _agent(service: GraphService, settings: Settings) -> Agent:
    """Build the agent, or exit with a clear message if the model settings are wrong."""
    try:
        llm = build_llm(settings)
    except ConfigurationError as error:
        raise SystemExit(str(error)) from error
    return Agent(InvestigationTools(GraphRepository(service)), settings, llm, TRACE_PATH)


def _ask(service: GraphService, settings: Settings, args: argparse.Namespace) -> None:
    """Answer a question and print the answer, with the route and calls if asked."""
    overrides = dict(item.split("=", 1) for item in args.override)
    settings = replace(
        settings, agent_variant=args.agent or settings.agent_variant, debug=args.debug or settings.debug
    )
    agent = _agent(service, settings)
    state = agent.ask(BRIEF_QUESTIONS.get(args.question.lower(), args.question), overrides or None)
    if args.approve and state.get("answer_mode") == "approval_required":
        pending = state["pending_approval"]
        print(f"(Approved by --approve: {pending.rows} rows in {pending.calls} calls)\n")
        state = agent.ask(pending.question, pending.overrides, approval=pending)
    print(state["answer"])
    if state.get("debug_log"):
        print(f"\nDebug log written to {state['debug_log']}")
    if args.trace:
        print(f"\n{format_trace(state)}")


def _chat(service: GraphService, settings: Settings) -> None:
    """Run the interactive shell. Characters the terminal cannot show must not end a session."""
    agent = _agent(service, settings)
    sys.stdout.reconfigure(errors="replace")
    model = "no model" if settings.llm_provider == "none" else settings.llm_model or settings.llm_provider
    color = use_color(sys.stdout, os.environ)
    if color:
        enable_windows_color()
    banner = f"Dependency investigation chat ({model}). Type /help for commands, /exit to leave."
    run_chat(agent, banner, theme=Theme(color))


def _evaluate(service: GraphService, settings: Settings, args: argparse.Namespace) -> None:
    """Run the golden scenarios and exit with status 1 if any fail."""
    tools = InvestigationTools(GraphRepository(service))
    try:
        build_llm(settings)
        failed = evaluate(tools, settings, args.mode or list(MODES), args.output, args.judge_model)
    except ConfigurationError as error:
        raise SystemExit(str(error)) from error
    if failed:
        raise SystemExit(1)


def main() -> None:
    """Run the requested depgraph command."""
    args = _parser().parse_args()
    if args.command == "query" and args.action == "list":
        _list_queries()
        return

    settings = load_settings()
    try:
        service = GraphService.connect(settings)
    except GraphUnavailable as error:
        raise SystemExit(str(error)) from error

    with service:
        if args.command == "query":
            _run_saved_query(service, args.id)
        elif args.command == "validate":
            _validate(service)
        elif args.command == "ask":
            _ask(service, settings, args)
        elif args.command == "chat":
            _chat(service, settings)
        elif args.command == "eval":
            _evaluate(service, settings, args)
        else:
            _ingest(service, args)


if __name__ == "__main__":
    main()
