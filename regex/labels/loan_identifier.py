"""
regex/labels/loan_identifier.py
────────────────────────────────
Label: LOAN_IDENTIFIER
Covers: Loan Number, Mortgage Number, Credit Facility Number.

Loan numbers are institution-specific (alphanumeric codes).
Strong context keywords mandatory.

Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# ─── Loan / Mortgage / Facility Number ───────────────────────────────────────
# Common: LN-2024-0001234, ML123456789, CF/2024/00001
_LOAN_PREFIXED = r"\b(?:LN|ML|MG|CF|FAC|LOAN|HLN|PL|HL|LAP)[\-/]?[A-Z0-9\-/]{4,20}\b"

# Numeric loan reference (10–16 digits)
_LOAN_NUMERIC = r"\b\d{10,16}\b"

# Generic alphanumeric (with required context)
_LOAN_GENERIC = r"\b[A-Za-z0-9\-/]{6,25}\b"

RULES = [
    RegexRule(
        entity="LOAN_IDENTIFIER",
        pattern=_LOAN_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed loan/mortgage/facility number (LN-, ML-, CF-, HL-, PL-, etc.)",
        sub_type="LOAN_PREFIXED",
        context_keywords=[
            "loan",
            "loan number",
            "loan no",
            "mortgage",
            "credit facility",
            "loan account",
            "loan id",
            "facility id",
        ],
    ),
    RegexRule(
        entity="LOAN_IDENTIFIER",
        pattern=_LOAN_NUMERIC,
        priority=Priority.MEDIUM,
        description="Numeric loan account number (10–16 digits)",
        sub_type="LOAN_NUMERIC",
        context_keywords=[
            "loan number",
            "loan no",
            "loan account",
            "mortgage number",
            "mortgage no",
            "facility number",
            "credit facility",
        ],
    ),
    RegexRule(
        entity="LOAN_IDENTIFIER",
        pattern=_LOAN_GENERIC,
        priority=Priority.LOW,
        description="Generic loan/mortgage identifier (alphanumeric, 6–25 chars)",
        sub_type="LOAN_GENERIC",
        context_keywords=[
            "loan id",
            "loan reference",
            "loan ref",
            "loan number",
            "mortgage id",
            "credit facility id",
            "facility reference",
        ],
    ),
]
