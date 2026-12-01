# Symbolic contract

`contract.py` exports `validate_contract(contract) -> list[str]` and `normalize_contract(contract) -> dict`.

Neither function may mutate its input. `validate_contract` returns human-readable errors (an empty list when the contract is valid). Mention the field name in each error. `normalize_contract` returns a deep copy, cleans the fields below, then validates. If errors remain, it raises `ValueError` whose message is `"; ".join(errors)`.

A bool is never a number and never an int. A number is a finite `int` or `float`.

## Top level

- `contract` is a dict.
- `project` is exactly `"DEMO_SCORE"`.
- `metadata` is a dict.
- `sequence` is a non-empty list of dicts.

## metadata

- `key`: `str` whose `strip()` is non-empty.
- `tempo_bpm`: finite number, strictly `> 0`.
- `sample_rate`: `int` equal to `48000`.
- `time_signature`: `str` of the form `"<num>/<den>"`. `int(num) > 0` and `int(den)` is one of `1, 2, 4, 8, 16, 32`. No extra characters.

## sequence[i]

- `index`: `int` equal to `i`.
- `t_start`, `t_end`, `duration_s`: finite numbers. `t_start >= 0`, `t_end > t_start`, and `abs((t_end - t_start) - duration_s) <= 1e-4`.
- For `i > 0`, `t_start >= sequence[i - 1]["t_end"] - 1e-6`. Touching notes are valid. Overlaps are not.
- `midi`: `int` in `0..127`.
- `f0_hz`: finite number. If `midi == 0`, `abs(f0_hz) <= 1e-6`. Otherwise `abs(f0_hz - 440.0 * (2.0 ** ((midi - 69) / 12.0))) <= 0.1`.
- `syllable` and `lyric`: `str`. When `midi > 0`, each `strip()` is non-empty. A rest (`midi == 0`) may use an empty string.
- `chord`: `str` whose `strip()` is non-empty.
- `style`: `str` exactly one of `plain`, `bright`, `soft`, `heavy`, `airy`.

## normalize_contract

On the copy, before validating:

- Strip `metadata["key"]` and `metadata["time_signature"]` when they are strings.
- For each sequence dict: set `index` to `i`. If `t_start` and `t_end` are numbers, set `duration_s` to `round(float(t_end) - float(t_start), 6)`. If `midi` is an int in `0..127`, set `f0_hz` to `0.0` when `midi == 0`, otherwise `round(440.0 * (2.0 ** ((midi - 69) / 12.0)), 2)`. Strip `syllable`, `lyric`, and `chord` when they are strings. If `style` is a string, set it to `style.strip().lower()`.
