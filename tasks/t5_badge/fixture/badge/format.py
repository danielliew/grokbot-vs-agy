def format_badge(digits: str) -> str:
    if len(digits) != 10 or not digits.isdigit():
        raise ValueError("need 10 digits")
    return f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"
