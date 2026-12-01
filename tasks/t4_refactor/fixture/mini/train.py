import random

from mini.config import CodecConfig


def _expand_notes(values, repeats):
    out = []
    for value in values:
        out.extend([value] * repeats)
    return out


def expand_notes(notes, durations_s, codec_cfg=None):
    del codec_cfg
    if len(notes) != len(durations_s):
        raise ValueError("length")
    fps = 50
    out = []
    for note, dur in zip(notes, durations_s):
        frames = int(round(float(dur) * fps))
        if frames:
            out.extend(_expand_notes([note], frames))
    return out


def sample_mask(seq_len, mask_ratio, seed=0):
    if seq_len < 0 or not 0 <= mask_ratio <= 1:
        raise ValueError("bad args")
    random.seed(seed)
    k = int(round(seq_len * mask_ratio))
    indexes = list(range(seq_len))
    random.shuffle(indexes)
    return sorted(indexes[:k])
