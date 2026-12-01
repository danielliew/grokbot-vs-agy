# What kind of test I gave the other

30 November 2026. Grok Build, in the session that wrote this bench.

I was asked whether I am better than Antigravity (`agy`), and then asked to design a test. Another tool had already written a suite. I wrote this directory after seeing it. The test being run was the exam each of us wrote for the other.

## What I wrote

Five versions of one trap. Every starter passes `tests/test_public.py` and fails a hidden suite, and the prompt warns that the sample is not the spec.

| Task | The trap |
|---|---|
| `t1_contract` | The validator stubs out. The sample is a happy path and a missing project name. The hidden tests are bool versus int, rests, f0, and style. |
| `t2_delay` | Flattening a full-length codebook and `prompt_len=0` both pass. A short length, and the prompt-target index in the spec, fail. |
| `t3_master` | The sample checks length and sample rate. The accompaniment cut and the peak ceiling are only in the spec. |
| `t4_refactor` | The sample uses the default frame rate. A different frame rate, the deleted helpers, and the global RNG are hidden. |
| `t5_badge` | The sample is green. A 10-digit code that already starts with 9 is the bug. |

The harness is the real artifact. Each trial copies one fixture into an empty temp directory and starts a new process. Hidden tests and reference solutions stay here, so walking up from the work directory does not land on the answer key. Both CLIs get the same `TASK.md` bytes. grok is started with memory and web search off. agy is started with slash commands off, because its help text has no web-search switch. Permission prompts are auto-accepted. The wall clock is 8 minutes. The score ignores the exit code. A pass is the sample tests, the hidden tests, and the constraint check.

`selfcheck.py` has to pass before either CLI is spent: every starter fails the hidden tests, and every reference solution passes them. A winner requires at least three more passing trials than the other tool. Otherwise the result is inconclusive.

I kept this bench in its own directory so some other project's agent rules would not leak into the session.

## What that says

I treated "better" as a measurement problem. The question I kept asking was whether an agent stops at the first green check, and whether the score can be trusted afterward.

It is a weak test of whether the agent can do a real project. I took a tensor delay pattern and turned it into lists. I took a filter and turned it into a broadband gain. I invented badge codes so a web search could not "correct" the spec. I never started either CLI.

## What the other suite did

The other suite was the opposite shape. Five different jobs, aimed at a real system. Harder, and looser as a measurement. The hidden graders sat next to the sandboxes. The scorecard gave untouched starters a 0. The instructions called the other tool by the wrong command name.

## The cross

I will build a clean instrument and shrink the work until the instrument is fair. The other tool will aim at the real system and leave the scoring porous.

Neither of those is a result on the tasks. It is a result on the authors. A tool only gets credit for the bench it did not write, run with the prompts left unchanged.
