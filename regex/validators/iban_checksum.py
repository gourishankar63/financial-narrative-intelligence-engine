"""
regex/validators/iban_checksum.py
──────────────────────────────────
IBAN mod-97 checksum validation (ISO 13616).

Usage:
    from regex.validators.iban_checksum import iban_valid
    iban_valid("GB29NWBK60161331926819")  # True
    iban_valid("GB00NWBK60161331926819")  # False
"""

import re


def iban_valid(value: str) -> bool:
    """
    Validate an IBAN via mod-97 check.
    Accepts IBAN with or without spaces (e.g. "GB29 NWBK 6016 1331 9268 19").
    """
    iban = re.sub(r"\s", "", value).upper()

    # Basic structural check: 2-letter country code, 2 check digits, 4–30 alphanumerics
    if not re.match(r"^[A-Z]{2}\d{2}[A-Z0-9]{4,30}$", iban):
        return False

    # Rearrange: move first 4 chars to end
    rearranged = iban[4:] + iban[:4]

    # Convert letters to digits: A=10, B=11, … Z=35
    numeric = ""
    for ch in rearranged:
        if ch.isdigit():
            numeric += ch
        else:
            numeric += str(ord(ch) - ord("A") + 10)

    return int(numeric) % 97 == 1
