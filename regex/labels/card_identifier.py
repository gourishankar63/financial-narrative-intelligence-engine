"""
regex/labels/card_identifier.py
────────────────────────────────
Label: CARD_IDENTIFIER
Covers: Payment card numbers (Visa, Mastercard, Amex, Discover, UnionPay, Maestro),
        card BINs (first 6 digits), and tokenized card representations.

Validator: Luhn algorithm (eliminates false positives from random digit strings).
Applied BEFORE BANK_IDENTIFIER (both can match long numeric strings).

Priority: HIGH
"""

from regex.base import Priority, RegexRule
from regex.validators.luhn import luhn_valid

# Generic 16-digit card number with optional space/hyphen separators
# Covers: Visa (4...), Mastercard (51-55, 2221-2720), Discover (6011, 622126-622925, 644-649, 65)
# UnionPay (62...), Maestro (6304, 6759, 6761-63)
_16_DIGIT = (
    r"\b"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{4}"
    r"\b"
)

# American Express: 15 digits in 4-6-5 format
_AMEX = (
    r"\b"
    r"3[47]\d{2}"
    r"[\s\-]?"
    r"\d{6}"
    r"[\s\-]?"
    r"\d{5}"
    r"\b"
)

# 19-digit (some Maestro / Visa Electron) — space/hyphen separated variants
_19_DIGIT = (
    r"\b"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{4}"
    r"[\s\-]?"
    r"\d{3}"
    r"\b"
)

# Card BIN (first 6 digits) — requires context to avoid false positives
_BIN = r"\b\d{6}\b"

RULES = [
    RegexRule(
        entity="CARD_IDENTIFIER",
        pattern=_AMEX,
        priority=Priority.HIGH,
        description="American Express card number (15 digits, 3x format: 4-6-5)",
        validator=luhn_valid,
        sub_type="AMEX_CARD",
    ),
    RegexRule(
        entity="CARD_IDENTIFIER",
        pattern=_19_DIGIT,
        priority=Priority.HIGH,
        description="19-digit card number (Maestro/Visa Electron, 4-4-4-4-3 format)",
        validator=luhn_valid,
        sub_type="CARD_19",
    ),
    RegexRule(
        entity="CARD_IDENTIFIER",
        pattern=_16_DIGIT,
        priority=Priority.HIGH,
        description="16-digit payment card number (Visa, Mastercard, Discover, UnionPay, etc.)",
        validator=luhn_valid,
        sub_type="CARD_16",
    ),
    RegexRule(
        entity="CARD_IDENTIFIER",
        pattern=_BIN,
        priority=Priority.MEDIUM,
        description="Card BIN (Bank Identification Number — first 6 digits)",
        sub_type="CARD_BIN",
        context_keywords=["bin", "card bin", "card type", "issuer bin", "bank identification"],
    ),
]
