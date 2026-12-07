"""
regex/labels/employee_identifier.py
─────────────────────────────────────
Label: EMPLOYEE_IDENTIFIER
Covers: Employee ID, Staff Number, Internal User ID.

Employee IDs are institution-specific. Context keywords are mandatory.

Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# ─── Prefixed Employee ID ─────────────────────────────────────────────────────
# Common: EMP001234, STF-2024-001, USR123
_EMP_PREFIXED = r"\b(?:EMP|STF|STAFF|USR|USER|EMPL|UID)[\-]?[A-Za-z0-9\-]{4,12}\b"

# ─── Numeric Employee Number ──────────────────────────────────────────────────
_EMP_NUMERIC = r"\b\d{4,10}\b"

# ─── Alphanumeric User ID ────────────────────────────────────────────────────
_EMP_GENERIC = r"\b[A-Za-z0-9_\-.]{4,20}\b"

RULES = [
    RegexRule(
        entity="EMPLOYEE_IDENTIFIER",
        pattern=_EMP_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed employee/staff/user ID (EMP-, STF-, USR-, UID-, etc.)",
        sub_type="EMP_PREFIXED",
        context_keywords=[
            "employee id",
            "employee number",
            "staff id",
            "staff number",
            "user id",
            "internal user",
            "emp id",
            "emp no",
        ],
    ),
    RegexRule(
        entity="EMPLOYEE_IDENTIFIER",
        pattern=_EMP_NUMERIC,
        priority=Priority.LOW,
        description="Numeric employee / staff number (4–10 digits)",
        sub_type="EMP_NUMERIC",
        context_keywords=[
            "employee id",
            "employee number",
            "staff id",
            "staff number",
            "staff no",
            "emp id",
            "emp number",
            "worker id",
        ],
    ),
    RegexRule(
        entity="EMPLOYEE_IDENTIFIER",
        pattern=_EMP_GENERIC,
        priority=Priority.LOW,
        description="Alphanumeric internal user / employee ID (4–20 chars)",
        sub_type="EMP_GENERIC",
        context_keywords=[
            "employee id",
            "user id",
            "internal user id",
            "login id",
            "staff id",
            "employee reference",
            "staff reference",
        ],
    ),
]
