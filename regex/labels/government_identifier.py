r"""
regex/labels/government_identifier.py
───────────────────────────────────────
Label: GOVERNMENT_IDENTIFIER
Covers: National identity documents and tax identifiers from major countries.

CONFLICT NOTES:
  - Aadhaar (12 digits) vs. CLABE (18 digits) vs. CNAPS (12 digits):
    Aadhaar uses context keywords; CLABE and CNAPS are under BANK_IDENTIFIER.
  - Passport pattern is broad — context keywords required.
  - PAN (India tax): [A-Z]{5}\d{4}[A-Z] is highly specific (no conflict risk).

Priority: HIGH (all identifiers)
"""

from regex.base import Priority, RegexRule

# ─── India ────────────────────────────────────────────────────────────────────

# Aadhaar: 12 digits (optionally space or hyphen separated as 4-4-4)
_AADHAAR = r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b"

# PAN (Permanent Account Number / India tax):
# 5 uppercase letters + 4 digits + 1 uppercase letter
_PAN_INDIA = r"\b[A-Z]{5}\d{4}[A-Z]\b"

# GSTIN (India GST): 2-digit state + PAN (10 chars) + entity number + Z + check digit
_GSTIN = r"\b\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]\b"

# Voter ID (EPIC): 3 letters + 7 digits
_VOTER_ID = r"\b[A-Z]{3}\d{7}\b"

# Driving License (India): state code (2 alpha) + RTO (2 alpha or digits) + year + number
_DL_INDIA = r"\b[A-Z]{2}\d{2}[\s]?\d{4}[\s]?\d{7}\b"

# ─── USA ─────────────────────────────────────────────────────────────────────

# SSN: XXX-XX-XXXX (no all-zeros in any group)
_SSN = r"\b(?!000|666|9\d{2})\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"

# EIN (Employer Identification Number): XX-XXXXXXX
_EIN = r"\b\d{2}-\d{7}\b"

# ITIN (Individual Taxpayer Identification Number): 9XX-XX-XXXX
_ITIN = r"\b9\d{2}-[78]\d-\d{4}\b"

# ─── Canada ──────────────────────────────────────────────────────────────────

# SIN: 3 groups of 3 digits separated by spaces or hyphens
_SIN = r"\b\d{3}[\s\-]\d{3}[\s\-]\d{3}\b"

# ─── UK ──────────────────────────────────────────────────────────────────────

# National Insurance Number (NI): 2 letters + 6 digits + 1 letter
_NI = r"\b[A-CEGHJ-PR-TW-Z]{2}\d{6}[ABCD]\b"

# ─── Europe ──────────────────────────────────────────────────────────────────

# VAT Number (generic EU format): 2-letter country + 2–12 alphanumeric
_VAT = r"\b[A-Z]{2}[A-Z0-9]{2,12}\b"

# TIN (generic): 9–12 digit tax identification number
_TIN = r"\b\d{9,12}\b"

# ─── International Passport ───────────────────────────────────────────────────

# Generic passport: 1–2 uppercase letters + 6–9 digits (broad — context required)
_PASSPORT = r"\b[A-Z]{1,2}\d{6,9}\b"

RULES = [
    # Highly specific — no context needed
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_PAN_INDIA,
        priority=Priority.HIGH,
        description="India PAN (Permanent Account Number) — AAAAA9999A format",
        sub_type="PAN_INDIA",
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_GSTIN,
        priority=Priority.HIGH,
        description="India GSTIN (GST Identification Number) — 15-char alphanumeric",
        sub_type="GSTIN",
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_SSN,
        priority=Priority.HIGH,
        description="US Social Security Number (SSN) — XXX-XX-XXXX",
        sub_type="SSN",
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_EIN,
        priority=Priority.HIGH,
        description="US Employer Identification Number (EIN) — XX-XXXXXXX",
        sub_type="EIN",
        context_keywords=["ein", "employer id", "federal tax", "employer identification"],
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_ITIN,
        priority=Priority.HIGH,
        description="US Individual Taxpayer Identification Number (ITIN) — 9XX-7X/8X-XXXX",
        sub_type="ITIN",
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_NI,
        priority=Priority.HIGH,
        description="UK National Insurance Number — AB123456C format",
        sub_type="NI_NUMBER",
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_SIN,
        priority=Priority.HIGH,
        description="Canada Social Insurance Number (SIN) — 3-3-3 digit groups",
        sub_type="SIN_CANADA",
        context_keywords=["sin", "social insurance", "canada"],
    ),
    # Moderate specificity — context keywords improve precision
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_AADHAAR,
        priority=Priority.HIGH,
        description="India Aadhaar number — 12 digits (optionally 4-4-4 grouped)",
        sub_type="AADHAAR",
        context_keywords=["aadhaar", "aadhar", "uid", "uidai", "unique identification"],
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_VOTER_ID,
        priority=Priority.MEDIUM,
        description="India Voter ID (EPIC) — 3 letters + 7 digits",
        sub_type="VOTER_ID",
        context_keywords=["voter", "epic", "election", "voter id"],
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_DL_INDIA,
        priority=Priority.MEDIUM,
        description="India Driving License — state code + RTO + year + number",
        sub_type="DL_INDIA",
        context_keywords=["driving license", "dl", "driving licence", "license number"],
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_VAT,
        priority=Priority.MEDIUM,
        description="EU VAT number — 2-letter country code + 2–12 alphanumeric chars",
        sub_type="VAT",
        context_keywords=["vat", "vat number", "tax number", "value added tax"],
    ),
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_TIN,
        priority=Priority.LOW,
        description="Tax Identification Number (TIN) — 9–12 digit generic",
        sub_type="TIN",
        context_keywords=["tin", "tax id", "tax identification", "taxpayer"],
    ),
    # Broad patterns — context always required
    RegexRule(
        entity="GOVERNMENT_IDENTIFIER",
        pattern=_PASSPORT,
        priority=Priority.MEDIUM,
        description="International passport number — 1–2 uppercase letters + 6–9 digits",
        sub_type="PASSPORT",
        context_keywords=["passport", "travel document", "mrz", "passport number"],
    ),
]
