"""Shared CLI helpers: severity model, exit codes, JSON/human output."""
from __future__ import annotations

import json
import os
import sys
from typing import Callable, Iterable

# Findings quote page text (emoji, Persian, ...). On Windows, piped output defaults to the legacy
# code page (cp1252) and crashes with UnicodeEncodeError, so force UTF-8 for every tool.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

# Exit codes used by every tool in this skill
EXIT_OK = 0            # ran successfully, nothing at/above the failure threshold
EXIT_FINDINGS = 1      # ran successfully, findings at/above the failure threshold
EXIT_USAGE = 2         # bad arguments / unreadable input
EXIT_ENV = 3           # missing dependency or environment problem

SEVERITIES = ("critical", "major", "minor", "info")
SEVERITY_RANK = {s: i for i, s in enumerate(SEVERITIES)}  # lower index = more severe


def at_or_above(severity: str, threshold: str) -> bool:
    """True if severity is as severe as, or more severe than, threshold."""
    return SEVERITY_RANK.get(severity, 99) <= SEVERITY_RANK.get(threshold, 99)


def count_by_severity(findings: Iterable[dict]) -> dict:
    counts = {s: 0 for s in SEVERITIES}
    for f in findings:
        counts[f.get("severity", "info")] = counts.get(f.get("severity", "info"), 0) + 1
    return counts


def die(msg: str, code: int = EXIT_USAGE) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def load_json(path: str):
    if not os.path.exists(path):
        die(f"file not found: {path}")
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        die(f"invalid JSON in {path}: line {exc.lineno} column {exc.colno}: {exc.msg}")
    except OSError as exc:
        die(f"cannot read {path}: {exc}")


def write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def emit(result: dict, as_json: bool, human: Callable[[dict], str], out_path: str | None = None) -> None:
    """Print JSON or human-readable output; optionally also save JSON to a file."""
    if out_path:
        write_json(out_path, result)
    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(human(result))


def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def sev_label(sev: str) -> str:
    if not supports_color():
        return sev.upper()
    colors = {"critical": "\033[1;31m", "major": "\033[31m", "minor": "\033[33m", "info": "\033[36m"}
    return f"{colors.get(sev, '')}{sev.upper()}\033[0m"
