#!/usr/bin/env python3
"""Kausen Sonar command line interface."""
import argparse
import json
import sys
from sonar import SonarError, inspect, index, status, analyze, audio


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kausen-sonar")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "index", "status"):
        p = sub.add_parser(name)
        p.add_argument("repo")
    p = sub.add_parser("analyze")
    p.add_argument("repo")
    p.add_argument("events", help="Explicitly supplied JSON array of normalized events")
    p.add_argument("--call-id", required=True)
    p = sub.add_parser("audio")
    p.add_argument("file")
    p.add_argument("--authorized", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect": result = inspect(args.repo)
        elif args.command == "index": result = index(args.repo)
        elif args.command == "status": result = status(args.repo)
        elif args.command == "analyze":
            with open(args.events, encoding="utf-8") as stream:
                result = analyze(args.repo, json.load(stream), args.call_id)
        else: result = audio(args.file, args.authorized)
        print(json.dumps(result, indent=2))
        return 0
    except (SonarError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": getattr(exc, "code", "INPUT_ERROR"), "message": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
