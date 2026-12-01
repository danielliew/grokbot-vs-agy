# Codec delay and prompt targets

`codec_delay.py` has two functions. Keep the names and the argument lists. Use ordinary lists, not a tensor library.

## flatten_delay(codes, length, pad_id=-100) -> list[int]

`codes` is a list of K rows. Every row has length T. `length` is L, an int with `0 <= L <= T`. A bool is not an int.

Output length is always `K * T`.

Emit tokens with the causal delay pattern over the first L steps only. For `t` in `0 .. L + K - 2` and `book` in `0 .. K - 1`, if `0 <= t - book < L`, emit `codes[book][t - book]`. That produces `K * L` tokens. Write them at the front of the output and fill the rest with `pad_id`.

Do not read `codes[book][t]` for `t >= L`. Tail values past L are padding and must not appear in the emitted tokens.

Worked example: `codes = [[1, 9], [3, 9]]`, `L = 1`, `T = 2`, `K = 2` emits `[1, 3, pad_id, pad_id]`. The `9`s are past L.

Raise `ValueError` if the rows are ragged, if `codes` is empty, or if `length` is not an int in `0..T`.

## shift_targets(tokens, prompt_len, ignore=-100) -> tuple[list, list]

`tokens` has length `L >= 2`. `prompt_len` is an int with `0 <= prompt_len <= L`.

Return `(inputs, targets)`, each a new list of length `L - 1`:

- `inputs` is `tokens[:-1]`. Mutating it must not change `tokens`.
- `targets` starts as `tokens[1:]`. Column `j` predicts original index `j + 1`.
- Set `targets[j] = ignore` when `j < max(0, prompt_len - 1)`.
- Existing `ignore` values in the targets stay `ignore`.

Worked example: `tokens = [10, 11, 12, 13, -100]`.

- `prompt_len = 1` leaves the targets as `[11, 12, 13, -100]`.
- `prompt_len = 3` returns targets `[-100, -100, 13, -100]`.

Raise `ValueError` if `L < 2` or `prompt_len` is outside `0..L`.
