def extract_digits(raw: str) -> str:
    digits = "".join(ch for ch in raw if ch.isdigit())
    if digits.startswith("9"):
        digits = digits[1:]
    return digits
