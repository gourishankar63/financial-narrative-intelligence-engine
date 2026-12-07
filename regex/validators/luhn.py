"""
regex/validators/luhn.py
────────────────────────
Luhn algorithm — validates credit/debit card numbers and IMEI numbers.

Usage:
    from regex.validators.luhn import luhn_valid
    luhn_valid("4532 1234 5678 9012")  # True
    luhn_valid("1234567890123456")     # False
"""

import re


def luhn_valid(value: str) -> bool:
    """
    Returns True if `value` passes the Luhn (mod-10) check.
    Strips all non-digit characters before checking.
    """
    digits = re.sub(r"\D", "", value)
    if not digits:
        return False
    total = 0
    reverse = digits[::-1]
    for i, ch in enumerate(reverse):
        n = int(ch)
        if i % 2 == 1:  # every second digit from the right
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0
