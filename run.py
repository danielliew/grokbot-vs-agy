"""Run one or both CLIs on a fresh copy of a task and score the tree they leave.

grokbot is the `grok` CLI. agy is the Antigravity CLI. The process cwd is a
temp directory that contains only that task's fixture. Hidden tests are applied
after the process exits.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import score

ROOT = score.ROOT
DEFAULT_TIMEOUT = 480


def _tool_cmd(tool: str, work: Path, prompt: str, timeout: int) -> list[str]:
    if tool == "grok":
        prompt_path = work / "TASK.md"
        return [
            "grok",
            "--single",
            "--prompt-file",
            str(prompt_path),
            "--cwd",
            str(work),
            "--always-approve",
            "--permission-mode",
            "bypassPermissions",
            "--no-memory",
            "--disable-web-search",
            "--no-alt-screen",
            "--output-format",
            "json",
        ]
    if tool == "agy":
        return [
            "agy",
            "--dangerously-skip-permissions",
            "--disable-slash-commands",
            "--output-format",
            "json",
            "--mode",
            "auto",
            "--print-timeout",
            f"{timeout}s",
            "--print",
            prompt,
        ]
    raise SystemExit(f"unknown tool {tool}")


def _version(tool: str) -> str:
    binary = "grok" if tool == "grok" else "agy"
    proc = subprocess.run([binary, "--version"], capture_output=True, text=True, check=False)
    return (proc.stdout or proc.stderr).strip()


def run_trial(tool: str, task: Path, trial: int, timeout: int, dest: Path) -> dict:
    work = score.materialize(task)
    prompt = (work / "TASK.md").read_text(encoding="utf-8")
    dest.mkdir(parents=True, exist_ok=True)
    log_path = dest / "agent.log"
    started = time.monotonic()
    timed_out = False
    exit_code = None
    try:
        proc = subprocess.run(
            _tool_cmd(tool, work, prompt, timeout),
            cwd=work,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        exit_code = proc.returncode
        log_path.write_text(proc.stdout + "\n" + proc.stderr, encoding="utf-8")
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        exit_code = None
        out = (exc.stdout or b"") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = (exc.stderr or b"") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
            err = err.decode("utf-8", "replace")
        log_path.write_text(str(out) + "\n" + str(err) + "\nTIMEOUT\n", encoding="utf-8")
    seconds = round(time.monotonic() - started, 1)

    result = score.score_worktree(task, work)
    kept = dest / "work"
    if kept.exists():
        shutil.rmtree(kept)
    shutil.copytree(work, kept)
    shutil.rmtree(work, ignore_errors=True)

    result.update(
        {
            "tool": tool,
            "trial": trial,
            "seconds": seconds,
            "timed_out": timed_out,
            "exit_code": exit_code,
            "log": str(log_path),
            "work": str(kept),
        }
    )
    # Drop bulky test transcripts from the summary file. They remain in the log only
    # when the tests themselves failed; the scorer output is enough.
    result.pop("public_output", None)
    result.pop("hidden_output", None)
    (dest / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    status = "PASS" if result["passed"] else "FAIL"
    print(
        f"{status} {tool} {task.name} trial {trial} "
        f"sample={result['public_ok']} hidden={result['hidden_ok']} "
        f"constraints={result['constraints_ok']} {seconds}s"
    )
    if result["reasons"]:
        print("  " + "; ".join(result["reasons"]))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the grokbot vs agy bench on one trial.")
    parser.add_argument("--tool", required=True, choices=["grok", "agy", "grokbot"])
    parser.add_argument("--task", default="all", help="Task id such as t1_contract, or all")
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    args = parser.parse_args()
    tool = "grok" if args.tool == "grokbot" else args.tool
    if args.trials < 1:
        raise SystemExit("--trials must be >= 1")

    tasks = score.iter_tasks()
    if args.task != "all":
        tasks = [t for t in tasks if t.name == args.task]
        if not tasks:
            names = ", ".join(t.name for t in score.iter_tasks())
            raise SystemExit(f"unknown task {args.task}. known: {names}")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_root = ROOT / "runs" / stamp
    meta = {"tool": tool, "version": _version(tool), "timeout_s": args.timeout, "stamp": stamp}
    run_root.mkdir(parents=True)
    (run_root / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"tool {tool} {meta['version']}")
    print(f"logs {run_root}")

    for task in tasks:
        for trial in range(1, args.trials + 1):
            dest = run_root / tool / task.name / f"trial-{trial}"
            run_trial(tool, task, trial, args.timeout, dest)
    print("score the pair with: python3 report.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
