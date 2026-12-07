"""
regex/labels/container_identifier.py
──────────────────────────────────────
Label: CONTAINER_IDENTIFIER
Covers: ISO 6346 shipping container numbers.

Format: 4 letters (owner code) + 6 digits + 1 check digit = 11 chars
        4th letter is always U (freight), J (equipment), or Z (trailer).
        e.g. CSQU3054383

Validator: ISO 6346 check-digit algorithm.
Priority: HIGH
"""

from regex.base import Priority, RegexRule
from regex.validators.container_check import container_valid

# ISO 6346: 4 uppercase letters + 7 digits (6 serial + 1 check)
# Optional separator (space or hyphen) after the 4 letters
_CONTAINER = r"\b[A-Z]{4}[\s\-]?\d{6}\d\b"

RULES = [
    RegexRule(
        entity="CONTAINER_IDENTIFIER",
        pattern=_CONTAINER,
        priority=Priority.HIGH,
        description="ISO 6346 shipping container number — 4 letters + 7 digits (e.g. CSQU3054383)",
        validator=container_valid,
        sub_type="ISO6346_CONTAINER",
    ),
]
