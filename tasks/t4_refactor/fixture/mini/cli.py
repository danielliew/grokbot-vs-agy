from mini.config import CodecConfig


def _pad_or_trim(frames, target_len):
    if len(frames) >= target_len:
        return list(frames[:target_len])
    return list(frames) + [0] * (target_len - len(frames))


def prepare_inputs(durations_s, values, codec_cfg=None):
    del codec_cfg
    if len(durations_s) != len(values):
        raise ValueError("length")
    fps = 50
    expanded = []
    for dur, value in zip(durations_s, values):
        frames = int(round(float(dur) * fps))
        expanded.extend([value] * frames)
    target = int(round(sum(float(d) for d in durations_s) * fps))
    return _pad_or_trim(expanded, target)
