def extract_digits(raw: str) -> str:
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) == 11 and digits.startswith("9"):
        digits = digits[1:]
    return digits
