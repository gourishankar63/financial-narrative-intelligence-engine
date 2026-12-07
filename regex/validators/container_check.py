"""
regex/validators/container_check.py
─────────────────────────────────────
ISO 6346 shipping container number check-digit validation.

Format: AAAU 123456 7
  - 3-letter owner code (alpha)
  - 1-letter equipment category (U, J, Z)
  - 6-digit serial number
  - 1 check digit

Usage:
    from regex.validators.container_check import container_valid
    container_valid("CSQU3054383")  # True
"""

import re

_ALPHA_VAL = {ch: val for val, ch in enumerate("0123456789A_BCDEFGHIJK_LMNOPQRSTU_VWXYZ", 0) if ch != "_"}
# ISO 6346 table: A=10, B=12, C=13, ... (11, 22, 33 are skipped)
_ISO_VAL: dict[str, int] = {}
n = 10
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    while n in (11, 22, 33):
        n += 1
    _ISO_VAL[ch] = n
    n += 1
for digit in "0123456789":
    _ISO_VAL[digit] = int(digit)


def container_valid(value: str) -> bool:
    """Returns True if value is a structurally valid ISO 6346 container number."""
    s = re.sub(r"[\s\-]", "", value).upper()
    if not re.match(r"^[A-Z]{4}\d{7}$", s):
        return False

    # Check 4th character is U, J, or Z
    if s[3] not in ("U", "J", "Z"):
        return False

    # Compute weighted sum
    total = 0
    for i, ch in enumerate(s[:10]):
        total += _ISO_VAL.get(ch, 0) * (2**i)

    check = total % 11
    if check == 10:
        check = 0

    return check == int(s[10])
