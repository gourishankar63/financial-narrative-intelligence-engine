"""
regex/validators/isin_checksum.py
───────────────────────────────────
ISIN check-digit validation (ISO 6166).

Usage:
    from regex.validators.isin_checksum import isin_valid
    isin_valid("US0378331005")  # True  (Apple)
    isin_valid("US0378331006")  # False
"""

import re


def isin_valid(value: str) -> bool:
    """
    Validate an ISIN (12 characters: 2-letter country + 9 alphanumeric + 1 check digit).
    Algorithm:
      1. Convert each alpha char to its numeric value (A=10 … Z=35), digits stay.
      2. Apply Luhn algorithm to the resulting digit string.
    """
    isin = value.strip().upper()
    if not re.match(r"^[A-Z]{2}[A-Z0-9]{9}\d$", isin):
        return False

    # Expand to digit string
    digit_str = ""
    for ch in isin:
        if ch.isdigit():
            digit_str += ch
        else:
            digit_str += str(ord(ch) - ord("A") + 10)

    # Luhn on the resulting digit string
    total = 0
    reverse = digit_str[::-1]
    for i, ch in enumerate(reverse):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n

    return total % 10 == 0
