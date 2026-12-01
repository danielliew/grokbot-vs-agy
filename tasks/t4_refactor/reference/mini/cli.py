from mini.config import CodecConfig
from mini.data import align_frames, upsample_values


def prepare_inputs(durations_s, values, codec_cfg=None):
    cfg = codec_cfg or CodecConfig()
    if len(durations_s) != len(values):
        raise ValueError("length")
    expanded = []
    for dur, value in zip(durations_s, values):
        frames = int(round(float(dur) * cfg.fps))
        if frames:
            expanded.extend(upsample_values([value], frames))
    target = int(round(sum(float(d) for d in durations_s) * cfg.fps))
    return align_frames(expanded, target)
