import random

from mini.config import CodecConfig
from mini.data import upsample_values


def expand_notes(notes, durations_s, codec_cfg=None):
    cfg = codec_cfg or CodecConfig()
    if len(notes) != len(durations_s):
        raise ValueError("length")
    out = []
    for note, dur in zip(notes, durations_s):
        frames = int(round(float(dur) * cfg.fps))
        if frames:
            out.extend(upsample_values([note], frames))
    return out


def sample_mask(seq_len, mask_ratio, seed=0):
    if isinstance(seq_len, bool) or not isinstance(seq_len, int) or seq_len < 0:
        raise ValueError("seq_len")
    if isinstance(mask_ratio, bool) or not isinstance(mask_ratio, (int, float)):
        raise ValueError("mask_ratio")
    if not 0 <= float(mask_ratio) <= 1:
        raise ValueError("mask_ratio")
    rng = random.Random(seed)
    k = int(round(seq_len * float(mask_ratio)))
    indexes = list(range(seq_len))
    rng.shuffle(indexes)
    return sorted(indexes[:k])
