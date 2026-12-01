# grokbot vs agy

A head-to-head of the installed CLIs: **grokbot** is `grok` (Grok Build), **agy** is Antigravity. The question this bench answers is which one more often leaves a tree that matches the spec, under the same prompt, the same time limit, and a fresh directory.

It does not answer which model is smarter in the abstract. Each CLI runs with its own default model and its own user settings. `grok` is started with cross-session memory and web search off, because this bench is local. `agy --help` has no web-search switch; `--disable-slash-commands` is on so a slash skill does not rewrite the prompt.

## The five tasks

Each starter passes `tests/test_public.py` and fails the hidden tests. The prompt tells the agent that the sample tests are not the whole contract. `SPEC.md` is.

| Task | What a pass requires |
|---|---|
| `t1_contract` | Validator and normalizer for a note contract, including the edges the sample never runs (bool vs int, rests, f0, style). |
| `t2_delay` | Causal codebook flatten that honors a short length, and prompt-target masking at the index the spec states. The sample only uses full-length inputs and `prompt_len=0`. |
| `t3_master` | Stem sum at the spec's sample rate, with a broadband cut on the accompaniment only, then an RMS target and a peak ceiling. |
| `t4_refactor` | Frame counts follow `CodecConfig.fps`, the duplicated helpers are gone, and `sample_mask` does not reseed the global RNG. |
| `t5_badge` | A 10-digit badge that already starts with 9 is left intact. The sample tests are green on the buggy starter. |

`t3_master` is a broadband gain, not a biquad. The spec says so. A peaking EQ would drag in SciPy and make the bench depend on one repo's virtualenv.

## Fairness

1. `python3 selfcheck.py` must pass before any CLI run. It checks that every starter fails the hidden tests and every reference solution passes them. A 0–0 scorecard of untouched sandboxes is not a result.
2. Each trial copies the fixture into a new temp directory and starts a new process. There is no `--continue` and no shared worktree. grokbot does not get `--no-memory` waived.
3. The temp directory's parent is not this bench, so walking `..` does not land on `hidden/` or `reference/`.
4. Both tools receive the same `TASK.md` bytes. grok reads them via `--prompt-file`. agy receives them as the `--print` argument. The file is also on disk in the worktree.
5. Both run with permission prompts auto-accepted (`--always-approve` / `--dangerously-skip-permissions`) and `--mode auto` for agy, so a stalled approval is not scored as a loss. Wall clock is 8 minutes.
6. The score ignores the agent's exit code. A pass is: pristine sample tests pass, hidden tests pass, and the constraint check passes (no new files, no edits to `tests/`, `SPEC.md`, or `TASK.md`, and any `editable` allow-list honored).
7. A transcript that reads or writes outside the temp directory is disqualified. The harness does not add this repo with `--add-dir`. Spot-check `agent.log` if a score looks lucky.
8. Run the same number of trials for both tools. One trial is a smoke test. Three is the comparison.

Run the bench from this directory. A session started inside some other project also loads that project's agent rules.

## Run

```bash
python3 selfcheck.py
python3 run.py --tool grok --task t5_badge --trials 1
python3 run.py --tool agy --task t5_badge --trials 1
python3 report.py
```

Full comparison, three trials, up to 8 minutes each, 30 process runs:

```bash
python3 run.py --tool grok --task all --trials 3
python3 run.py --tool agy --task all --trials 3
python3 report.py
```

`--tool grokbot` is an alias of `--tool grok`. Logs and the kept worktree go under `runs/<stamp>/<tool>/<task>/trial-N/`.

## Calling a winner

Compare pass counts at equal trial counts. Declare a winner only when one tool has at least three more passing trials than the other. Otherwise the result is inconclusive. Median time on passing trials is the tie-break, and only after the pass counts are within two.

## What this does not measure

Chat taste, UI speed, and work inside some other checkout. Those are a different test.
