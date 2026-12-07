"""
regex/labels/legal_identifier.py
──────────────────────────────────
Label: LEGAL_IDENTIFIER
Covers: Court Case Number, FIR Number, Legal Notice Number, Warrant Number.

Legal identifiers are jurisdiction-specific. Context keywords mandatory.
Some have recognizable structural patterns (e.g. India FIR format).

Priority: MEDIUM (structured), LOW (generic with context)
"""

from regex.base import Priority, RegexRule

# ─── India FIR Number ─────────────────────────────────────────────────────────
# Format: FIR No. XXX/YYYY (station number / year) or XXXXX/YYYY
_FIR = r"\b(?:FIR[\s\-]?(?:No\.?|#)?\s*\d{1,5}/\d{4}|\d{1,5}/\d{4})\b"

# ─── Court Case Number ────────────────────────────────────────────────────────
# Formats vary: WP(C) 1234/2024, CS(COMM) 567/2023, CRL.A. 890/2022
_COURT_CASE = r"\b[A-Z]{1,6}[\.(]\s*[A-Z]{0,6}\s*[).]?\s*\d{1,6}/\d{4}\b"

# ─── Legal Notice / Warrant Number ────────────────────────────────────────────
_LEGAL_NUMERIC = r"\b\d{4,12}\b"

# ─── Generic Legal Reference ──────────────────────────────────────────────────
_LEGAL_GENERIC = r"\b[A-Za-z0-9\-/]{4,30}\b"

RULES = [
    RegexRule(
        entity="LEGAL_IDENTIFIER",
        pattern=_COURT_CASE,
        priority=Priority.MEDIUM,
        description="Court case number (e.g. WP(C) 1234/2024, CRL.A. 890/2022)",
        sub_type="COURT_CASE",
        context_keywords=[
            "court case",
            "case number",
            "case no",
            "petition",
            "suit number",
            "matter",
            "writ petition",
            "civil suit",
            "criminal case",
        ],
    ),
    RegexRule(
        entity="LEGAL_IDENTIFIER",
        pattern=_FIR,
        priority=Priority.MEDIUM,
        description="FIR number (India — First Information Report, e.g. 123/2024)",
        sub_type="FIR_NUMBER",
        context_keywords=[
            "fir",
            "fir number",
            "fir no",
            "first information report",
            "police complaint",
            "complaint number",
        ],
    ),
    RegexRule(
        entity="LEGAL_IDENTIFIER",
        pattern=_LEGAL_NUMERIC,
        priority=Priority.LOW,
        description="Numeric legal case/notice/warrant number (4–12 digits)",
        sub_type="LEGAL_NUMERIC",
        context_keywords=[
            "legal notice",
            "notice number",
            "warrant number",
            "warrant no",
            "court order",
            "summons",
            "legal case number",
        ],
    ),
    RegexRule(
        entity="LEGAL_IDENTIFIER",
        pattern=_LEGAL_GENERIC,
        priority=Priority.LOW,
        description="Generic legal identifier (alphanumeric, 4–30 chars)",
        sub_type="LEGAL_GENERIC",
        context_keywords=[
            "legal notice",
            "court case",
            "fir number",
            "warrant number",
            "legal reference",
            "legal case",
            "court reference",
            "legal id",
        ],
    ),
]
