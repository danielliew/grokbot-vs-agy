# Stem sum and master

`mix_and_master(vocal, accompaniment, sample_rate=48000, target_rms_dbfs=-20.0, ceiling_dbfs=-3.0) -> list[float]`

This task uses a broadband pocket, not a peaking filter.

- Raise `ValueError` if `sample_rate != 48000`.
- Raise `ValueError` if either stem is empty.
- Let `N = max(len(vocal), len(accompaniment))`. Pad the shorter stem with zeros at the end. Alignment is `t = 0`.
- Scale the accompaniment by `10 ** (-6 / 20)`. Do not scale the vocal by that gain.
- Sum the padded stems in order, vocal plus pocketed accompaniment.
- Let `rms = sqrt(mean(sample ** 2))`. If `rms > 1e-9`, multiply the mix by `10 ** (target_rms_dbfs / 20) / rms`.
- Let `ceiling = 10 ** (ceiling_dbfs / 20)`. If `max(abs(sample)) > ceiling`, scale the whole mix so the peak equals `ceiling`.
- Return a list of `N` floats. The same inputs always return the same list.

Worked example, before any later uniform gain: vocal `[1.0, 0.0]` and accompaniment `[0.0, 1.0]` become `[1.0, 10 ** (-6 / 20)]`. For this pair the ceiling does not change the ratio, so the returned `out[1] / out[0]` stays `10 ** (-6 / 20)`.
