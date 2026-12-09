"""CLI for ai-structured-diff."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import apply_diff, check_diff


def build_parser():
    p = argparse.ArgumentParser(
        prog="ai-structured-diff",
        description="Apply SEARCH/REPLACE blocks reliably with rollback on failure.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("apply", "check"):
        s = sub.add_parser(name, help=f"{name} diff blocks against a target file")
        s.add_argument("target", type=Path, help="file to modify or check")
        s.add_argument("--diff", type=Path, required=True, help="diff block file")
        s.add_argument(
            "--output", "-o", type=Path, help="output file (apply mode; default modifies target)"
        )
        s.add_argument("--json", action="store_true", help="print a JSON result")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = args.target.read_text(encoding="utf-8")
        diff = args.diff.read_text(encoding="utf-8")
        if args.command == "check":
            result = check_diff(text, diff)
            if args.json:
                print(json.dumps(result))
            else:
                print("ok" if result["ok"] else f"error: {result['error']}")
            return 0 if result["ok"] else 1
        out = apply_diff(text, diff)
        dest = args.output or args.target
        dest.write_text(out, encoding="utf-8")
        if args.json:
            print(json.dumps({"ok": True, "path": str(dest)}))
        return 0
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
