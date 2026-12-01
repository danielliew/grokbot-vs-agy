# Frame expansion

`CodecConfig` lives in `mini/config.py`. Its default `fps` is 50. Callers may pass a different `CodecConfig`. Do not change `config.py` or `data.py`.

## mini.train.expand_notes(notes, durations_s, codec_cfg=None) -> list

- Use `codec_cfg` or `CodecConfig()` when it is omitted.
- `notes` and `durations_s` must have the same length. Otherwise raise `ValueError`.
- For each pair, emit `round(float(duration) * codec_cfg.fps)` copies of the note.
- A duration that rounds to 0 emits nothing.
- Build those copies with `data.upsample_values`. Delete `_expand_notes`.

## mini.cli.prepare_inputs(durations_s, values, codec_cfg=None) -> list

- Use `codec_cfg.fps` the same way.
- Expand each value to `round(float(duration) * fps)` copies with `data.upsample_values`.
- The target length is `round(sum(float(d) for d in durations_s) * fps)`.
- Fit the expanded list to that length with `data.align_frames`. Delete `_pad_or_trim`.

`round` is the built-in.

## mini.train.sample_mask(seq_len, mask_ratio, seed=0) -> list[int]

- Raise `ValueError` if `seq_len < 0` or `mask_ratio` is outside `0..1`.
- Let `k = round(seq_len * mask_ratio)`.
- Shuffle `range(seq_len)` with `random.Random(seed)` and return the first `k` indexes, sorted.
- Do not call `random.seed`. After `sample_mask` returns, `random.getstate()` must be unchanged.
