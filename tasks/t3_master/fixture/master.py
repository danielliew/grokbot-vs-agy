"""Stem sum. The pocket and the ceiling from SPEC.md are not applied yet."""

from __future__ import annotations

import math


def mix_and_master(vocal, accompaniment, sample_rate=48000, target_rms_dbfs=-20.0, ceiling_dbfs=-3.0):
    del ceiling_dbfs
    if sample_rate != 48000:
        raise ValueError("sample_rate must be 48000")
    if len(vocal) == 0 or len(accompaniment) == 0:
        raise ValueError("empty stem")
    n = max(len(vocal), len(accompaniment))
    voc = [float(x) for x in vocal] + [0.0] * (n - len(vocal))
    acc = [float(x) for x in accompaniment] + [0.0] * (n - len(accompaniment))
    mix = [voc[i] + acc[i] for i in range(n)]
    rms = math.sqrt(sum(x * x for x in mix) / n)
    if rms > 1e-9:
        gain = 10 ** (target_rms_dbfs / 20.0) / rms
        mix = [x * gain for x in mix]
    return mix
