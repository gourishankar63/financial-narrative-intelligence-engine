"""
regex/labels/terminal_identifier.py
─────────────────────────────────────
Label: TERMINAL_IDENTIFIER
Covers: ATM ID, POS Terminal ID, Kiosk ID, Terminal Serial Number.

Terminal identifiers are institution-assigned and vary in format.
Context keywords are mandatory.

Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# ─── ATM / POS Terminal ID ────────────────────────────────────────────────────
# Typically 8-character alphanumeric (ISO 8583 field 41)
_TERMINAL_8 = r"\b[A-Za-z0-9]{8}\b"

# Longer terminal identifiers (10–16 chars)
_TERMINAL_LONG = r"\b[A-Za-z0-9\-]{10,16}\b"

# Numeric serial number (8–12 digits)
_TERMINAL_SERIAL = r"\b\d{8,12}\b"

# Prefixed terminal IDs: ATM-, POS-, TRM-, KSK-
_TERMINAL_PREFIXED = r"\b(?:ATM|POS|TRM|KSK|TERM|KIOSK)[\-]?[A-Za-z0-9\-]{4,16}\b"

RULES = [
    RegexRule(
        entity="TERMINAL_IDENTIFIER",
        pattern=_TERMINAL_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed terminal ID (ATM-, POS-, TRM-, KSK-, etc.)",
        sub_type="TERMINAL_PREFIXED",
        context_keywords=["atm", "atm id", "pos terminal", "terminal id", "kiosk id", "terminal identifier", "pos id"],
    ),
    RegexRule(
        entity="TERMINAL_IDENTIFIER",
        pattern=_TERMINAL_8,
        priority=Priority.MEDIUM,
        description="8-character terminal ID (ISO 8583 field 41 format)",
        sub_type="TERMINAL_8CHAR",
        context_keywords=["terminal id", "atm id", "pos terminal id", "terminal identifier", "pos id", "kiosk id"],
    ),
    RegexRule(
        entity="TERMINAL_IDENTIFIER",
        pattern=_TERMINAL_LONG,
        priority=Priority.LOW,
        description="Long terminal identifier (10–16 alphanumeric chars)",
        sub_type="TERMINAL_LONG",
        context_keywords=[
            "terminal id",
            "terminal number",
            "terminal serial",
            "atm id",
            "pos terminal",
            "terminal identifier",
        ],
    ),
    RegexRule(
        entity="TERMINAL_IDENTIFIER",
        pattern=_TERMINAL_SERIAL,
        priority=Priority.LOW,
        description="Terminal serial number (8–12 digits)",
        sub_type="TERMINAL_SERIAL",
        context_keywords=[
            "terminal serial",
            "serial number",
            "terminal serial number",
            "atm serial",
            "pos serial",
            "device serial",
        ],
    ),
]
