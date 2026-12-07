"""
regex/labels/merchant_identifier.py
─────────────────────────────────────
Label: MERCHANT_IDENTIFIER
Covers: Merchant ID, MCC (Merchant Category Code), Merchant Terminal ID,
        Acquirer Merchant ID.

MCC is a well-known 4-digit code (ISO 18245) — semi-structured.
Other merchant IDs are institution-specific.

Priority: HIGH (MCC — 4-digit, well-defined), MEDIUM (others with context)
"""

from regex.base import Priority, RegexRule

# ─── MCC (Merchant Category Code) ────────────────────────────────────────────
# ISO 18245: exactly 4 digits, range 0000–9999
_MCC = r"\b\d{4}\b"

# ─── Merchant ID ──────────────────────────────────────────────────────────────
# Typically 8–15 alphanumeric chars (acquirer-assigned)
_MERCHANT_ID = r"\b[A-Za-z0-9]{8,15}\b"

# ─── Acquirer Merchant ID ────────────────────────────────────────────────────
# Often 15 digits (ISO 8583 format)
_ACQUIRER_MID = r"\b\d{15}\b"

# ─── Terminal ID ──────────────────────────────────────────────────────────────
_TERMINAL_ID = r"\b[A-Za-z0-9]{6,12}\b"

RULES = [
    RegexRule(
        entity="MERCHANT_IDENTIFIER",
        pattern=_MCC,
        priority=Priority.HIGH,
        description="MCC (Merchant Category Code) — 4-digit ISO 18245 code",
        sub_type="MCC",
        context_keywords=[
            "mcc",
            "merchant category",
            "merchant category code",
            "mcc code",
            "category code",
            "sic code",
            "merchant type",
        ],
    ),
    RegexRule(
        entity="MERCHANT_IDENTIFIER",
        pattern=_ACQUIRER_MID,
        priority=Priority.MEDIUM,
        description="Acquirer Merchant ID (15-digit ISO 8583 format)",
        sub_type="ACQUIRER_MID",
        context_keywords=[
            "acquirer merchant id",
            "acquirer mid",
            "mid",
            "merchant id",
            "acquirer id",
            "acquiring bank id",
        ],
    ),
    RegexRule(
        entity="MERCHANT_IDENTIFIER",
        pattern=_MERCHANT_ID,
        priority=Priority.MEDIUM,
        description="Merchant ID (8–15 alphanumeric chars)",
        sub_type="MERCHANT_ID",
        context_keywords=[
            "merchant id",
            "merchant identifier",
            "mid",
            "merchant no",
            "merchant number",
            "merchant ref",
        ],
    ),
    RegexRule(
        entity="MERCHANT_IDENTIFIER",
        pattern=_TERMINAL_ID,
        priority=Priority.LOW,
        description="Merchant terminal ID (6–12 alphanumeric chars)",
        sub_type="MERCHANT_TERMINAL",
        context_keywords=["merchant terminal", "terminal id", "pos terminal", "merchant terminal id"],
    ),
]
