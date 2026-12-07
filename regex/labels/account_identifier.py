"""
regex/labels/account_identifier.py
────────────────────────────────────
Label: ACCOUNT_IDENTIFIER
Covers: Account Number, Virtual Account Number, Wallet ID, Customer ID,
        CIF Number, Account Alias, Account Reference, Account IBAN Alias.

These are highly bank-specific (e.g. India accounts are 9–18 digits,
US accounts are 6–17 digits). Strong context keywords required for all.

Priority: MEDIUM (all require context)
"""

from regex.base import Priority, RegexRule

# ─── Account Number ───────────────────────────────────────────────────────────
# India: 9–18 digits. US: 6–17 digits. Generic: 6–20 digits.
_ACCOUNT_NUMBER = r"\b\d{6,20}\b"

# ─── CIF Number (Customer Information File) ───────────────────────────────────
# Typically 8–12 digits
_CIF = r"\b\d{8,12}\b"

# ─── Virtual Account Number ───────────────────────────────────────────────────
# Often prefixed with a virtual account prefix (alphanumeric, institution-specific)
_VIRTUAL_ACCOUNT = r"\b[A-Z0-9]{4,6}\d{6,16}\b"

# ─── Account Alias / IBAN Alias ───────────────────────────────────────────────
# Phone number as alias, email as alias, or alphanumeric alias
_ACCOUNT_ALIAS = r"\b[A-Za-z0-9@.\-_+]{5,64}\b"

# ─── Wallet / Customer ID ─────────────────────────────────────────────────────
_WALLET_ID = r"\b[A-Za-z0-9\-_]{6,40}\b"

RULES = [
    RegexRule(
        entity="ACCOUNT_IDENTIFIER",
        pattern=_ACCOUNT_NUMBER,
        priority=Priority.MEDIUM,
        description="Bank account number (6–20 digits)",
        sub_type="ACCOUNT_NUMBER",
        context_keywords=[
            "account number",
            "account no",
            "acct no",
            "acct number",
            "bank account",
            "savings account",
            "current account",
            "account #",
            "a/c no",
            "a/c number",
        ],
    ),
    RegexRule(
        entity="ACCOUNT_IDENTIFIER",
        pattern=_CIF,
        priority=Priority.MEDIUM,
        description="CIF number (Customer Information File, 8–12 digits)",
        sub_type="CIF_NUMBER",
        context_keywords=["cif", "cif number", "customer information", "customer id", "cif no"],
    ),
    RegexRule(
        entity="ACCOUNT_IDENTIFIER",
        pattern=_VIRTUAL_ACCOUNT,
        priority=Priority.MEDIUM,
        description="Virtual account number (alphanumeric prefix + digits)",
        sub_type="VIRTUAL_ACCOUNT",
        context_keywords=["virtual account", "va number", "virtual a/c", "vpa", "virtual account no"],
    ),
    RegexRule(
        entity="ACCOUNT_IDENTIFIER",
        pattern=_WALLET_ID,
        priority=Priority.LOW,
        description="Wallet ID or Customer ID (alphanumeric, 6–40 chars)",
        sub_type="WALLET_ID",
        context_keywords=[
            "wallet id",
            "wallet number",
            "customer id",
            "cust id",
            "account alias",
            "iban alias",
            "account reference",
            "account ref",
        ],
    ),
]
