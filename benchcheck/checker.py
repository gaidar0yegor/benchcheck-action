"""Heuristic honesty checks for Python benchmark scripts.

Stdlib only. AST + regex heuristics — flags missing basics, never proves
a benchmark is correct.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

# (rule_id, severity, message, patterns that satisfy the rule)
RULES = [
    ("warmup", "error", "No warmup detected before timing",
     [r"warm_?up", r"for\s+_\s+in\s+range\(\s*(?:[2-9]|\d{2,})\s*\)\s*:\s*\n\s*\w+\("]),
    ("cuda-sync", "error", "Timing without CUDA synchronization",
     [r"synchronize\s*\(", r"torch\.cuda\.Event", r"cuda\.synchronize"]),
    ("correctness", "error", "No correctness check (allclose/assert) found",
     [r"allclose", r"assert", r"assert_close", r"np\.testing"]),
    ("aa-control", "warning", "No A/A control (same code timed twice) detected",
     [r"a_?a_?control", r"aa_control", r"baseline.*baseline", r"control_run"]),
    ("variance", "warning", "Single run / no variance (median, stdev, repeats) reported",
     [r"median", r"stdev", r"std\s*\(", r"percentile", r"p50|p95|p99", r"statistics\."]),
    ("size", "warning", "Speedup claimed without problem size",
     [r"\bN\s*=", r"size\s*=", r"shape", r"elements", r"\bM\s*,\s*N\s*,\s*K\b"]),
]

TIMING_HINTS = re.compile(r"perf_counter|time\.time|timeit|benchmark|bench_|speedup", re.I)
SPEEDUP_CLAIM = re.compile(r"speedup|faster|×|x\s+faster", re.I)


@dataclass
class Finding:
    path: str
    rule: str
    severity: str
    message: str
    line: int = 1

    def annotation(self) -> str:
        level = "error" if self.severity == "error" else "warning"
        return f"::{level} file={self.path},line={self.line},title=benchcheck/{self.rule}::{self.message}"


def check_source(source: str, path: str = "<memory>") -> list[Finding]:
    """Return findings for one benchmark source. Non-benchmark files: []."""
    if not TIMING_HINTS.search(source):
        return []
    # Validate syntax; a broken file is itself a finding.
    try:
        ast.parse(source)
    except SyntaxError as e:
        return [Finding(path, "syntax", "error", f"Unparseable Python: {e.msg}", e.lineno or 1)]

    findings = []
    for rule, severity, message, patterns in RULES:
        if rule == "cuda-sync" and "cuda" not in source.lower() and "torch" not in source:
            continue  # CPU-only bench: sync rule does not apply
        if rule == "size" and not SPEEDUP_CLAIM.search(source):
            continue  # no speedup claim, no size requirement
        if not any(re.search(p, source, re.I | re.M) for p in patterns):
            findings.append(Finding(path, rule, severity, message))
    return findings


def check_path(root: str | Path) -> list[Finding]:
    root = Path(root)
    files = [root] if root.is_file() else sorted(root.rglob("*.py"))
    findings: list[Finding] = []
    for f in files:
        try:
            source = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        findings.extend(check_source(source, str(f)))
    return findings


def summary_table(findings: list[Finding]) -> str:
    if not findings:
        return "benchcheck: no findings. Heuristics passed — not proof of correctness."
    lines = ["| File | Rule | Severity | Finding |", "|---|---|---|---|"]
    for f in findings:
        lines.append(f"| {f.path} | {f.rule} | {f.severity} | {f.message} |")
    return "\n".join(lines)
