"""
regex/labels/branch_identifier.py
───────────────────────────────────
Label: BRANCH_IDENTIFIER
Covers: Branch Code, Branch Number, Branch ID.

Branch codes are bank/country-specific (3–6 digits or alphanumeric).
Strong context required to avoid overlap with ABA routing, IFSC, etc.

Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# ─── Numeric Branch Code ──────────────────────────────────────────────────────
# India: 4–6 digit branch code. US: 9-digit ABA is handled separately.
# Generic: 3–6 digits
_BRANCH_NUMERIC = r"\b\d{3,6}\b"

# ─── Alphanumeric Branch ID ───────────────────────────────────────────────────
_BRANCH_ALPHA = r"\b[A-Za-z0-9]{3,10}\b"

# ─── Prefixed Branch Code ─────────────────────────────────────────────────────
_BRANCH_PREFIXED = r"\b(?:BR|BCH|BRANCH|BRN|BRC)[\-]?[A-Za-z0-9]{2,8}\b"

RULES = [
    RegexRule(
        entity="BRANCH_IDENTIFIER",
        pattern=_BRANCH_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed branch identifier (BR-, BCH-, BRANCH-, etc.)",
        sub_type="BRANCH_PREFIXED",
        context_keywords=["branch", "branch code", "branch id", "branch number", "branch no"],
    ),
    RegexRule(
        entity="BRANCH_IDENTIFIER",
        pattern=_BRANCH_NUMERIC,
        priority=Priority.LOW,
        description="Numeric branch code (3–6 digits)",
        sub_type="BRANCH_NUMERIC",
        context_keywords=["branch code", "branch number", "branch no", "branch id", "branch identifier", "bank branch"],
    ),
    RegexRule(
        entity="BRANCH_IDENTIFIER",
        pattern=_BRANCH_ALPHA,
        priority=Priority.LOW,
        description="Alphanumeric branch ID (3–10 chars)",
        sub_type="BRANCH_ALPHA",
        context_keywords=["branch code", "branch id", "branch number", "branch identifier", "branch ref"],
    ),
]
