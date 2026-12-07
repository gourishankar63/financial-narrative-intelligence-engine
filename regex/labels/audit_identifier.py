"""
regex/labels/audit_identifier.py
──────────────────────────────────
Label: AUDIT_IDENTIFIER
Covers: Approval ID, Audit ID, Maker ID, Checker ID, Created By ID, Modified By ID.

These are internal system identifiers for maker-checker workflows.
Context keywords are mandatory.

Priority: LOW (all require strong context)
"""

from regex.base import Priority, RegexRule

# ─── Prefixed Audit IDs ───────────────────────────────────────────────────────
_AUDIT_PREFIXED = r"\b(?:AUD|AUDIT|APR|APRVL|MKR|MAKER|CHK|CHECKER|AUTH)[\-]?[A-Za-z0-9\-]{4,16}\b"

# ─── Numeric Audit / Approval ID ─────────────────────────────────────────────
_AUDIT_NUMERIC = r"\b\d{6,16}\b"

# ─── User/Login ID format (for maker/checker/creator) ───────────────────────
# Typically a login name: alphanumeric + underscore, 4–20 chars
_USER_LOGIN = r"\b[A-Za-z][A-Za-z0-9_\.]{3,19}\b"

RULES = [
    RegexRule(
        entity="AUDIT_IDENTIFIER",
        pattern=_AUDIT_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed audit/approval/maker/checker ID",
        sub_type="AUDIT_PREFIXED",
        context_keywords=["audit id", "approval id", "maker id", "checker id", "authorizer id", "audit trail"],
    ),
    RegexRule(
        entity="AUDIT_IDENTIFIER",
        pattern=_USER_LOGIN,
        priority=Priority.LOW,
        description="User login ID used in maker/checker/created-by/modified-by fields",
        sub_type="USER_LOGIN",
        context_keywords=[
            "maker id",
            "checker id",
            "created by",
            "modified by",
            "approved by",
            "authorised by",
            "authorized by",
            "maker",
            "checker",
            "audit user",
        ],
    ),
    RegexRule(
        entity="AUDIT_IDENTIFIER",
        pattern=_AUDIT_NUMERIC,
        priority=Priority.LOW,
        description="Numeric audit/approval ID (6–16 digits)",
        sub_type="AUDIT_NUMERIC",
        context_keywords=[
            "audit id",
            "approval id",
            "audit number",
            "approval number",
            "audit reference",
            "approval ref",
        ],
    ),
]
