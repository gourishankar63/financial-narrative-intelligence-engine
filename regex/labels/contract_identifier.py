"""
regex/labels/contract_identifier.py
─────────────────────────────────────
Label: CONTRACT_IDENTIFIER
Covers: Contract Number, Agreement Number, Policy Agreement ID.

Organization-specific. Context keywords mandatory.

Priority: MEDIUM (prefixed), LOW (generic)
"""

from regex.base import Priority, RegexRule

# ─── Prefixed Contract / Agreement Number ────────────────────────────────────
_CONTRACT_PREFIXED = r"\b(?:CONT|CONTRACT|AGR|AGMT|AGT|POL|POLICY|MOU|NDA|SLA)[\-/]?[A-Za-z0-9\-/]{4,20}\b"

# ─── Year/Sequence format ─────────────────────────────────────────────────────
_CONTRACT_YEAR_SEQ = r"\b(?:19|20)\d{2}[\-/][A-Za-z0-9]{4,12}\b"

# ─── Generic numeric ──────────────────────────────────────────────────────────
_CONTRACT_NUMERIC = r"\b\d{6,15}\b"

# ─── Generic alphanumeric ────────────────────────────────────────────────────
_CONTRACT_GENERIC = r"\b[A-Za-z0-9\-/]{6,30}\b"

RULES = [
    RegexRule(
        entity="CONTRACT_IDENTIFIER",
        pattern=_CONTRACT_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed contract/agreement ID (CONT-, AGR-, MOU-, NDA-, SLA-, etc.)",
        sub_type="CONTRACT_PREFIXED",
        context_keywords=[
            "contract number",
            "contract no",
            "agreement number",
            "agreement no",
            "contract id",
            "agreement id",
            "contract reference",
        ],
    ),
    RegexRule(
        entity="CONTRACT_IDENTIFIER",
        pattern=_CONTRACT_YEAR_SEQ,
        priority=Priority.MEDIUM,
        description="Contract number in YYYY/XXXXXX format",
        sub_type="CONTRACT_YEAR_SEQ",
        context_keywords=["contract number", "agreement number", "policy agreement", "contract id", "agreement id"],
    ),
    RegexRule(
        entity="CONTRACT_IDENTIFIER",
        pattern=_CONTRACT_NUMERIC,
        priority=Priority.LOW,
        description="Numeric contract / agreement number (6–15 digits)",
        sub_type="CONTRACT_NUMERIC",
        context_keywords=[
            "contract number",
            "agreement number",
            "contract no",
            "agreement no",
            "contract id",
            "policy agreement id",
        ],
    ),
    RegexRule(
        entity="CONTRACT_IDENTIFIER",
        pattern=_CONTRACT_GENERIC,
        priority=Priority.LOW,
        description="Generic contract/agreement identifier (alphanumeric, 6–30 chars)",
        sub_type="CONTRACT_GENERIC",
        context_keywords=[
            "contract number",
            "agreement number",
            "contract id",
            "agreement id",
            "policy agreement",
            "contract reference",
        ],
    ),
]
