def upsample_values(values, repeats):
    if repeats < 1:
        raise ValueError("repeats")
    out = []
    for value in values:
        out.extend([value] * repeats)
    return out


def align_frames(frames, target_len, pad=0):
    if target_len < 0:
        raise ValueError("target_len")
    if len(frames) >= target_len:
        return list(frames[:target_len])
    return list(frames) + [pad] * (target_len - len(frames))
