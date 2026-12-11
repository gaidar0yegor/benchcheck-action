"""CLI: python -m benchcheck [path] [--fail-on error|warning|never]"""
from __future__ import annotations

import argparse
import os
import sys

from .checker import check_path, summary_table


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="benchcheck")
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--fail-on", choices=["error", "warning", "never"], default="error")
    args = p.parse_args(argv)

    findings = check_path(args.path)
    for f in findings:
        print(f.annotation())
    table = summary_table(findings)
    print(table)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write("## benchcheck\n\n" + table + "\n")

    if args.fail_on == "never":
        return 0
    severities = {"error"} if args.fail_on == "error" else {"error", "warning"}
    return 1 if any(f.severity in severities for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
