from badge.digits import extract_digits
from badge.format import format_badge


def normalize_badge(raw: str) -> str:
    return format_badge(extract_digits(raw))
