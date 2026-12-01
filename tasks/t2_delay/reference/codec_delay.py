"""Delay flatten and prompt targets."""

from __future__ import annotations


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def flatten_delay(codes, length, pad_id=-100):
    if not codes or not isinstance(codes, list) or not all(isinstance(row, list) for row in codes):
        raise ValueError("codes must be a non-empty list of rows")
    width = len(codes[0])
    if any(len(row) != width for row in codes):
        raise ValueError("ragged codes")
    if not _is_int(length) or length < 0 or length > width:
        raise ValueError("length")
    k = len(codes)
    flat = []
    for t in range(length + k - 1):
        for book in range(k):
            src = t - book
            if 0 <= src < length:
                flat.append(codes[book][src])
    if len(flat) != k * length:
        raise RuntimeError("delay pattern did not emit K * L tokens")
    return flat + [pad_id] * (k * width - len(flat))


def shift_targets(tokens, prompt_len, ignore=-100):
    if not isinstance(tokens, list) or len(tokens) < 2:
        raise ValueError("tokens")
    if not _is_int(prompt_len) or prompt_len < 0 or prompt_len > len(tokens):
        raise ValueError("prompt_len")
    inputs = list(tokens[:-1])
    targets = list(tokens[1:])
    mask_until = max(0, prompt_len - 1)
    for j in range(min(mask_until, len(targets))):
        targets[j] = ignore
    return inputs, targets
