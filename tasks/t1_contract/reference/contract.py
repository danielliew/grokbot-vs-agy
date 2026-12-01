"""Symbolic contract validator."""

from __future__ import annotations

import copy
import math

STYLES = {"plain", "bright", "soft", "heavy", "airy"}
DENOMS = {1, 2, 4, 8, 16, 32}


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _valid_time_signature(value) -> bool:
    if not isinstance(value, str) or "/" not in value:
        return False
    num, den = value.split("/", 1)
    if not num.isdigit() or not den.isdigit():
        return False
    return int(num) > 0 and int(den) in DENOMS


def validate_contract(contract):
    if not isinstance(contract, dict):
        return ["contract must be a dict"]
    errors: list[str] = []
    if contract.get("project") != "DEMO_SCORE":
        errors.append("project must be DEMO_SCORE")

    metadata = contract.get("metadata")
    if not isinstance(metadata, dict):
        errors.append("metadata must be a dict")
        metadata = {}
    key = metadata.get("key")
    if not isinstance(key, str) or key.strip() == "":
        errors.append("key must be a non-empty string")
    tempo = metadata.get("tempo_bpm")
    if not _is_number(tempo) or tempo <= 0:
        errors.append("tempo_bpm must be a finite number > 0")
    sample_rate = metadata.get("sample_rate")
    if not _is_int(sample_rate) or sample_rate != 48000:
        errors.append("sample_rate must be 48000")
    if not _valid_time_signature(metadata.get("time_signature")):
        errors.append("time_signature must be <num>/<den>")

    sequence = contract.get("sequence")
    if not isinstance(sequence, list) or len(sequence) == 0:
        errors.append("sequence must be a non-empty list")
        return errors

    prev_end = None
    for i, item in enumerate(sequence):
        prefix = f"sequence[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be a dict")
            continue
        index = item.get("index")
        if not _is_int(index) or index != i:
            errors.append(f"{prefix}.index must equal {i}")
        t_start = item.get("t_start")
        t_end = item.get("t_end")
        duration = item.get("duration_s")
        if not _is_number(t_start) or t_start < 0:
            errors.append(f"{prefix}.t_start must be >= 0")
        if not _is_number(t_end) or not _is_number(t_start) or t_end <= t_start:
            errors.append(f"{prefix}.t_end must be > t_start")
        if (
            _is_number(t_start)
            and _is_number(t_end)
            and (not _is_number(duration) or abs((t_end - t_start) - duration) > 1e-4)
        ):
            errors.append(f"{prefix}.duration_s must match t_end - t_start")
        if prev_end is not None and _is_number(t_start) and t_start < prev_end - 1e-6:
            errors.append(f"{prefix}.t_start overlaps the previous note")
        if _is_number(t_end):
            prev_end = t_end

        midi = item.get("midi")
        midi_ok = _is_int(midi) and 0 <= midi <= 127
        if not midi_ok:
            errors.append(f"{prefix}.midi must be an int in 0..127")
        f0 = item.get("f0_hz")
        if not _is_number(f0):
            errors.append(f"{prefix}.f0_hz must be a finite number")
        elif midi_ok and midi == 0 and abs(f0) > 1e-6:
            errors.append(f"{prefix}.f0_hz must be 0 when midi is 0")
        elif midi_ok and midi > 0 and abs(f0 - _hz(midi)) > 0.1:
            errors.append(f"{prefix}.f0_hz does not match midi")

        syllable = item.get("syllable")
        lyric = item.get("lyric")
        if not isinstance(syllable, str) or (midi_ok and midi > 0 and syllable.strip() == ""):
            errors.append(f"{prefix}.syllable must be a non-empty string")
        if not isinstance(lyric, str) or (midi_ok and midi > 0 and lyric.strip() == ""):
            errors.append(f"{prefix}.lyric must be a non-empty string")
        chord = item.get("chord")
        if not isinstance(chord, str) or chord.strip() == "":
            errors.append(f"{prefix}.chord must be a non-empty string")
        style = item.get("style")
        if not isinstance(style, str) or style not in STYLES:
            errors.append(f"{prefix}.style is not allowed")
    return errors


def normalize_contract(contract):
    if not isinstance(contract, dict):
        raise ValueError("contract must be a dict")
    out = copy.deepcopy(contract)
    metadata = out.get("metadata")
    if isinstance(metadata, dict):
        if isinstance(metadata.get("key"), str):
            metadata["key"] = metadata["key"].strip()
        if isinstance(metadata.get("time_signature"), str):
            metadata["time_signature"] = metadata["time_signature"].strip()
    sequence = out.get("sequence")
    if isinstance(sequence, list):
        for i, item in enumerate(sequence):
            if not isinstance(item, dict):
                continue
            item["index"] = i
            t_start = item.get("t_start")
            t_end = item.get("t_end")
            if _is_number(t_start) and _is_number(t_end):
                item["duration_s"] = round(float(t_end) - float(t_start), 6)
            midi = item.get("midi")
            if _is_int(midi) and 0 <= midi <= 127:
                item["f0_hz"] = 0.0 if midi == 0 else round(_hz(midi), 2)
            for field in ("syllable", "lyric", "chord"):
                if isinstance(item.get(field), str):
                    item[field] = item[field].strip()
            if isinstance(item.get("style"), str):
                item["style"] = item["style"].strip().lower()
    errors = validate_contract(out)
    if errors:
        raise ValueError("; ".join(errors))
    return out
