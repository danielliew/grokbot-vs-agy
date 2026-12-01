"""Summarize every result.json under runs/."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import score

RUNS = score.ROOT / "runs"


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def main() -> int:
    rows = []
    if not RUNS.exists():
        print("no runs yet")
        return 0
    for path in sorted(RUNS.rglob("result.json")):
        rows.append(json.loads(path.read_text(encoding="utf-8")))
    if not rows:
        print("no runs yet")
        return 0

    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        grouped[(row["tool"], row["task"])].append(row)

    tasks = sorted({task for _, task in grouped})
    tools = sorted({tool for tool, _ in grouped})
    print(f"{'task':<16}" + "".join(f"{tool:>16}" for tool in tools))
    totals = {tool: [0, 0] for tool in tools}
    for task in tasks:
        cells = []
        for tool in tools:
            trials = grouped.get((tool, task), [])
            passed = sum(1 for trial in trials if trial["passed"])
            n = len(trials)
            totals[tool][0] += passed
            totals[tool][1] += n
            cells.append(f"{passed}/{n}" if n else "-")
        print(f"{task:<16}" + "".join(f"{cell:>16}" for cell in cells))
    total_cells = [f"{totals[tool][0]}/{totals[tool][1]}" for tool in tools]
    print(f"{'TOTAL':<16}" + "".join(f"{cell:>16}" for cell in total_cells))

    print("\nmedian seconds on passing trials")
    for tool in tools:
        times = [row["seconds"] for row in rows if row["tool"] == tool and row["passed"]]
        med = _median(times)
        shown = f"{med:.0f}s" if med is not None else "none passed"
        print(f"  {tool}: {shown}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
