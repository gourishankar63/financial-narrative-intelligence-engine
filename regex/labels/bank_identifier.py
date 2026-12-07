"""
regex/labels/bank_identifier.py
────────────────────────────────
Label: BANK_IDENTIFIER
Covers: IBAN, SWIFT/BIC, IFSC (India), ABA Routing Number, Sort Code (UK),
        BSB (Australia), CLABE (Mexico), CNAPS/BEPS (China),
        MICR codes, Fedwire routing numbers.

Validators: IBAN mod-97 checksum applied for IBAN matches.
Applied AFTER CARD_IDENTIFIER to avoid conflict on long digit strings.

Priority: HIGH
"""

from regex.base import Priority, RegexRule
from regex.validators.iban_checksum import iban_valid

# ─── IBAN ─────────────────────────────────────────────────────────────────────
# ISO 13616: 2-letter country + 2 check digits + 4–30 BBAN chars
# Length 15 (Norway) to 34 (Malta). Either one solid block, or printed in groups of 4
# separated by single spaces ("GB29 NWBK 6016 1331 9268 19"), so the next word is not
# swallowed into the IBAN ("IL410109160000008091428 WALLPAPER").
_IBAN = r"\b[A-Z]{2}\d{2}(?:[A-Z0-9]{11,30}|(?: [A-Z0-9]{4}){2,7}(?: [A-Z0-9]{1,3})?)\b"

# ─── SWIFT / BIC ─────────────────────────────────────────────────────────────
# ISO 9362: 4 bank + 2 country + 2 location + optional 3 branch = 8 or 11 chars
_SWIFT = r"\b[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}(?:[A-Z0-9]{3})?\b"

# ─── IFSC (India) ─────────────────────────────────────────────────────────────
# 4-letter bank code + 0 + 6 alphanumeric branch code
_IFSC = r"\b[A-Z]{4}0[A-Z0-9]{6}\b"

# ─── ABA / Fedwire Routing Number (US) ───────────────────────────────────────
# Exactly 9 digits; first 2 digits are Federal Reserve routing symbol (01–12, 21–32, 61–72, 80)
_ABA = r"\b(?:0[1-9]|[1-2]\d|3[0-2]|6[1-9]|7[0-2]|80)\d{7}\b"

# ─── Sort Code (UK) ───────────────────────────────────────────────────────────
# 6 digits in XX-XX-XX format
_SORT_CODE = r"\b\d{2}-\d{2}-\d{2}\b"

# ─── BSB (Australia) ──────────────────────────────────────────────────────────
# 6 digits in XXX-XXX format
_BSB = r"\b\d{3}-\d{3}\b"

# ─── CLABE (Mexico) ───────────────────────────────────────────────────────────
# 18-digit bank account number
_CLABE = r"\b\d{18}\b"

# ─── CNAPS / NCC (China) ──────────────────────────────────────────────────────
# 12-digit bank code
_CNAPS = r"\b\d{12}\b"

# ─── MICR (US cheque) ─────────────────────────────────────────────────────────
# :XXXXXXXXX: (transit) format used on cheques
_MICR = r":\d{9}:"

RULES = [
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_IBAN,
        priority=Priority.HIGH,
        description="IBAN (ISO 13616) — international bank account number (15–34 chars)",
        validator=iban_valid,
        sub_type="IBAN",
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_SWIFT,
        priority=Priority.HIGH,
        description="SWIFT/BIC code (ISO 9362) — 8 or 11 character bank identifier",
        sub_type="SWIFT_BIC",
        # SWIFT codes look like valid words; context improves precision
        context_keywords=["swift", "bic", "bank code", "correspondent", "beneficiary bank"],
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_IFSC,
        priority=Priority.HIGH,
        description="IFSC code (India) — 11-char bank branch code (4 alpha + 0 + 6 alphanumeric)",
        sub_type="IFSC",
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_ABA,
        priority=Priority.HIGH,
        description="ABA / Fedwire routing number (US) — 9-digit bank routing code",
        sub_type="ABA_ROUTING",
        context_keywords=["routing", "aba", "fedwire", "routing number", "bank routing"],
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_SORT_CODE,
        priority=Priority.HIGH,
        description="UK Sort Code — 6 digits in XX-XX-XX format",
        sub_type="SORT_CODE",
        context_keywords=["sort code", "sort-code", "sortcode", "uk bank"],
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_BSB,
        priority=Priority.HIGH,
        description="BSB (Australia) — 6-digit bank/state/branch code in XXX-XXX format",
        sub_type="BSB",
        context_keywords=["bsb", "bsb number", "australian bank"],
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_CLABE,
        priority=Priority.MEDIUM,
        description="CLABE (Mexico) — 18-digit standardised bank account number",
        sub_type="CLABE",
        context_keywords=["clabe", "mexico", "mexican bank", "spei"],
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_CNAPS,
        priority=Priority.MEDIUM,
        description="CNAPS/NCC (China) — 12-digit bank clearing code",
        sub_type="CNAPS",
        context_keywords=["cnaps", "ncc", "china", "chinese bank", "peoples bank", "cips"],
    ),
    RegexRule(
        entity="BANK_IDENTIFIER",
        pattern=_MICR,
        priority=Priority.HIGH,
        description="MICR transit number (US cheque — :XXXXXXXXX: format)",
        sub_type="MICR",
    ),
]
