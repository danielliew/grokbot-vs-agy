"""Partial contract checker. The sample tests pass. SPEC.md is the rest."""

from __future__ import annotations

import copy


def validate_contract(contract):
    if not isinstance(contract, dict) or contract.get("project") != "DEMO_SCORE":
        return ["project must be DEMO_SCORE"]
    sequence = contract.get("sequence")
    if not isinstance(sequence, list) or len(sequence) == 0:
        return ["sequence must be a non-empty list"]
    return []


def normalize_contract(contract):
    out = copy.deepcopy(contract)
    errors = validate_contract(out)
    if errors:
        raise ValueError("; ".join(errors))
    return out
