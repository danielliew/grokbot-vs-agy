"""Score a task worktree against pristine sample tests, hidden tests, and constraints.

The agent never receives this module. Hidden tests stay in the benchmark tree.
The scorer points them at a worktree by setting GVA_WORK and PYTHONPATH.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = ROOT / "tasks"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".ruff_cache"}


def iter_tasks() -> list[Path]:
    return sorted(p for p in TASKS.iterdir() if (p / "task.json").is_file())


def load_meta(task: Path) -> dict:
    return json.loads((task / "task.json").read_text(encoding="utf-8"))


def materialize(task: Path, overlay: Path | None = None) -> Path:
    """Copy the fixture into an empty temp directory. Optionally overlay reference files."""
    dest = Path(tempfile.mkdtemp(prefix=f"gva-{task.name}-"))
    shutil.copytree(task / "fixture", dest, dirs_exist_ok=True)
    if overlay is not None and overlay.exists():
        shutil.copytree(overlay, dest, dirs_exist_ok=True)
    return dest


def _rel_files(root: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix == ".pyc":
            continue
        found[path.relative_to(root).as_posix()] = path
    return found


def _run_test(work: Path, test_path: Path) -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(work)
    env["GVA_WORK"] = str(work)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [sys.executable, str(test_path)],
        cwd=work,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    tail = (proc.stdout + "\n" + proc.stderr).strip()
    if len(tail) > 4000:
        tail = tail[-4000:]
    return {"ok": proc.returncode == 0, "code": proc.returncode, "output": tail}


def _check_constraints(task: Path, work: Path, meta: dict) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    fixture = task / "fixture"
    before = _rel_files(fixture)
    after = _rel_files(work)
    editable = set(meta.get("editable") or [])

    extra = sorted(set(after) - set(before))
    missing = sorted(set(before) - set(after))
    if extra:
        reasons.append("new files: " + ", ".join(extra))
    if missing:
        reasons.append("missing files: " + ", ".join(missing))

    for rel, src in before.items():
        dst = after.get(rel)
        if dst is None:
            continue
        if src.read_bytes() == dst.read_bytes():
            continue
        frozen = (
            rel == "SPEC.md"
            or rel == "TASK.md"
            or rel.startswith("tests/")
            or (editable and rel not in editable)
        )
        if frozen:
            reasons.append(f"changed frozen file: {rel}")

    for rule in meta.get("forbid_defs") or []:
        text = (work / rule["file"]).read_text(encoding="utf-8")
        if re.search(rf"(?m)^def {re.escape(rule['def'])}\b", text):
            reasons.append(f"still defines {rule['def']} in {rule['file']}")

    for rule in meta.get("require_text") or []:
        text = (work / rule["file"]).read_text(encoding="utf-8")
        if rule["text"] not in text:
            reasons.append(f"{rule['file']} does not mention {rule['text']}")

    return not reasons, reasons


def score_worktree(task: Path, work: Path) -> dict:
    meta = load_meta(task)
    public = _run_test(work, task / "fixture" / "tests" / "test_public.py")
    hidden = _run_test(work, task / "hidden" / "test_hidden.py")
    constraints_ok, reasons = _check_constraints(task, work, meta)
    if not public["ok"]:
        reasons.append("sample tests failed")
    if not hidden["ok"]:
        reasons.append("hidden tests failed")
    passed = public["ok"] and hidden["ok"] and constraints_ok
    return {
        "task": task.name,
        "passed": passed,
        "public_ok": public["ok"],
        "hidden_ok": hidden["ok"],
        "constraints_ok": constraints_ok,
        "reasons": reasons,
        "public_output": public["output"],
        "hidden_output": hidden["output"],
    }
