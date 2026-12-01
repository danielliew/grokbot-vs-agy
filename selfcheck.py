"""Prove the bench is discriminative before either CLI is spent.

Every starter must match task.json on the sample tests and the hidden tests.
Every reference overlay must pass sample tests, hidden tests, and constraints.
"""

from __future__ import annotations

import shutil
import sys

import score


def main() -> int:
    failed = 0
    for task in score.iter_tasks():
        meta = score.load_meta(task)
        fresh = score.materialize(task)
        try:
            got = score.score_worktree(task, fresh)
        finally:
            shutil.rmtree(fresh, ignore_errors=True)

        expect_public = meta["fixture_public"] == "pass"
        expect_hidden = meta["fixture_hidden"] == "pass"
        ok = got["public_ok"] is expect_public and got["hidden_ok"] is expect_hidden
        if not ok:
            failed += 1
            print(f"FAIL {task.name} starter public={got['public_ok']} hidden={got['hidden_ok']}")
            print(got["public_output"])
            print(got["hidden_output"])
        else:
            print(
                f"ok   {task.name} starter sample={meta['fixture_public']} "
                f"hidden={meta['fixture_hidden']}"
            )

        solved = score.materialize(task, overlay=task / "reference")
        try:
            solved_score = score.score_worktree(task, solved)
        finally:
            shutil.rmtree(solved, ignore_errors=True)
        if not solved_score["passed"]:
            failed += 1
            print(f"FAIL {task.name} reference {solved_score['reasons']}")
            print(solved_score["public_output"])
            print(solved_score["hidden_output"])
        else:
            print(f"ok   {task.name} reference passes")

    if failed:
        print(f"{failed} self-check(s) failed")
        return 1
    print("self-check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
