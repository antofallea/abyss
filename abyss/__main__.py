import argparse
import json
import sqlite3
from pathlib import Path

from rift import LimitExceeded, loads
from strata import StaleRevision

from . import Case, Session
from .replay import replay


def parser():
    cli = argparse.ArgumentParser(prog="abyss", description="Explore competing explanations")
    cli.add_argument("--db", help="SQLite journal for one case")
    cli.add_argument("--branch", default="main")
    actions = cli.add_subparsers(dest="action", required=True)

    def action(name, help):
        sub = actions.add_parser(name, help=help)
        sub.add_argument("case", type=Path)
        return sub

    ask = action("ask", "explain a question and plan observations")
    ask.add_argument("question")
    ask.add_argument("--at", type=int)
    ask.add_argument("--budget", type=int)
    ask.add_argument("--tree", action="store_true")
    check = action("replay", "verify a workbench export in an isolated session")
    check.add_argument("snapshot", type=Path)
    action("mcp", "serve this case as read-only MCP tools on stdio")
    observe = action("observe", "record an external measurement")
    observe.add_argument("probe")
    observe.add_argument("answer", choices=("yes", "no"))
    undo = action("retract", "withdraw an observation")
    undo.add_argument("target", type=int)
    for sub in (observe, undo):
        sub.add_argument("--source", required=True)
        sub.add_argument("--expected", type=int, required=True, help="last seen branch revision")
    fork = action("fork", "create an alternative history")
    fork.add_argument("name")
    fork.add_argument("revision", type=int)
    action("branches", "list branch tips")
    diff = action("diff", "compare answers between revisions")
    diff.add_argument("question")
    diff.add_argument("before", type=int)
    diff.add_argument("after", type=int)
    return cli


def run(args):
    if args.action == "replay":
        return replay(Case.load(args.case), loads(args.snapshot.read_text("utf-8")))
    if args.action != "ask" and not args.db:
        raise ValueError("use --db FILE for persistent history")
    case = Case.load(args.case)
    with Session(case, args.db or ":memory:") as s:
        if args.action == "ask":
            return s.report(args.question, branch=args.branch, revision=args.at,
                            budget=args.budget, tree=args.tree)
        if args.action == "diff":
            return s.compare(args.question, args.before, args.after)
        if args.action == "fork":
            s.log.fork(args.name, args.revision)
        if args.action in ("observe", "retract"):
            kwargs = dict(source=args.source, expected=args.expected, branch=args.branch)
            if args.action == "observe":
                s.observe(args.probe, args.answer == "yes", **kwargs)
            else:
                s.log.retract(args.target, **kwargs)
        return s.log.branches()


def main():
    cli = parser()
    args = cli.parse_args()
    try:
        if args.action == "mcp":
            from .server import serve
            serve(args.case.read_text("utf-8"))
            return
        result = run(args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, KeyError, OSError, LimitExceeded, StaleRevision, sqlite3.Error,
            RecursionError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
