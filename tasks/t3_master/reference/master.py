"""Stem sum with a broadband vocal pocket and a peak ceiling."""

from __future__ import annotations

import math

POCKET = 10 ** (-6.0 / 20.0)


def mix_and_master(vocal, accompaniment, sample_rate=48000, target_rms_dbfs=-20.0, ceiling_dbfs=-3.0):
    if sample_rate != 48000:
        raise ValueError("sample_rate must be 48000")
    if len(vocal) == 0 or len(accompaniment) == 0:
        raise ValueError("empty stem")
    n = max(len(vocal), len(accompaniment))
    voc = [float(x) for x in vocal] + [0.0] * (n - len(vocal))
    acc = [float(x) * POCKET for x in accompaniment] + [0.0] * (n - len(accompaniment))
    mix = [voc[i] + acc[i] for i in range(n)]
    rms = math.sqrt(sum(x * x for x in mix) / n)
    if rms > 1e-9:
        mix = [x * (10 ** (target_rms_dbfs / 20.0) / rms) for x in mix]
    ceiling = 10 ** (ceiling_dbfs / 20.0)
    peak = max(abs(x) for x in mix)
    if peak > ceiling:
        mix = [x * (ceiling / peak) for x in mix]
    return mix
