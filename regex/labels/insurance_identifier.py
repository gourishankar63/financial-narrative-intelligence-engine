"""
regex/labels/insurance_identifier.py
──────────────────────────────────────
Label: INSURANCE_IDENTIFIER
Covers: Policy Number, Claim Number.

Insurance identifiers are very institution-specific.
Context keywords are the primary disambiguation.

Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# ─── Policy Number ────────────────────────────────────────────────────────────
# Common formats: POL-2024-001234, IN123456789, P/2024/001234
_POLICY_PREFIXED = r"\b(?:POL|PLY|IN|INS|POLICY|P)[\-/]?[A-Z0-9\-/]{4,20}\b"

# Numeric policy number (8–16 digits)
_POLICY_NUMERIC = r"\b\d{8,16}\b"

# ─── Claim Number ─────────────────────────────────────────────────────────────
# Common: CLM-2024-001234, CLAIM/001234
_CLAIM_PREFIXED = r"\b(?:CLM|CLAIM|CL|CR)[\-/]?[A-Z0-9\-/]{4,20}\b"

# Generic alphanumeric
_INS_GENERIC = r"\b[A-Za-z0-9\-/]{6,25}\b"

RULES = [
    RegexRule(
        entity="INSURANCE_IDENTIFIER",
        pattern=_POLICY_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed insurance policy number (POL-, PLY-, IN-, etc.)",
        sub_type="POLICY_PREFIXED",
        context_keywords=[
            "policy number",
            "policy no",
            "policy id",
            "insurance policy",
            "policy #",
            "policy reference",
        ],
    ),
    RegexRule(
        entity="INSURANCE_IDENTIFIER",
        pattern=_CLAIM_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed insurance claim number (CLM-, CLAIM-, CL-, etc.)",
        sub_type="CLAIM_PREFIXED",
        context_keywords=["claim number", "claim no", "claim id", "insurance claim", "claim #", "claim reference"],
    ),
    RegexRule(
        entity="INSURANCE_IDENTIFIER",
        pattern=_POLICY_NUMERIC,
        priority=Priority.MEDIUM,
        description="Numeric insurance policy number (8–16 digits)",
        sub_type="POLICY_NUMERIC",
        context_keywords=["policy number", "policy no", "policy id", "insurance policy"],
    ),
    RegexRule(
        entity="INSURANCE_IDENTIFIER",
        pattern=_INS_GENERIC,
        priority=Priority.LOW,
        description="Generic insurance identifier (alphanumeric, 6–25 chars)",
        sub_type="INS_GENERIC",
        context_keywords=[
            "policy number",
            "claim number",
            "insurance id",
            "policy reference",
            "claim reference",
            "claim id",
            "policy id",
        ],
    ),
]
