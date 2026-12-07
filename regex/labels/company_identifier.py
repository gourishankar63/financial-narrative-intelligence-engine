"""
regex/labels/company_identifier.py
────────────────────────────────────
Label: COMPANY_IDENTIFIER
Covers: LEI (Legal Entity Identifier), DUNS Number, Stock Symbols/Tickers,
        and generic company registration numbers.

Stock Symbol: context-keyword gated (1–5 uppercase letters is too generic alone).

Priority: HIGH (LEI, DUNS), MEDIUM (company reg), LOW (stock symbol)
"""

from regex.base import Priority, RegexRule

# ─── LEI (Legal Entity Identifier) ───────────────────────────────────────────
# ISO 17442: exactly 20 chars — 18 alphanumeric + 2 check digits
_LEI = r"\b[A-Z0-9]{18}\d{2}\b"

# ─── DUNS Number ─────────────────────────────────────────────────────────────
# 9-digit number, sometimes formatted as XX-XXX-XXXX
_DUNS_FORMATTED = r"\b\d{2}-\d{3}-\d{4}\b"
_DUNS_RAW = r"\b\d{9}\b"

# ─── Stock Symbol / Ticker ────────────────────────────────────────────────────
# 1–5 uppercase letters (NYSE, NASDAQ, BSE, NSE, LSE, etc.)
# MUST have context keywords — too generic otherwise
_STOCK_SYMBOL = r"\b[A-Z]{1,5}\b"

# ─── Company Registration Number (generic, multi-country) ────────────────────
# Patterns vary widely; best covered contextually
# UK: 8 digits or 2 letters + 6 digits
_CRN_UK = r"\b(?:[A-Z]{2}\d{6}|\d{8})\b"

# India CIN: 21-char alphanumeric (U/L + 5 digits + 2 alpha + 4 digits + 3 alpha + 6 digits)
_CIN_INDIA = r"\b[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}\b"

# Generic company registration: alphanumeric with optional hyphens (5–15 chars)
_CRN_GENERIC = r"\b[A-Z0-9]{2,4}[\-]?[A-Z0-9]{4,12}\b"

RULES = [
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_LEI,
        priority=Priority.HIGH,
        description="Legal Entity Identifier (LEI, ISO 17442) — 20-char alphanumeric",
        sub_type="LEI",
        context_keywords=["lei", "legal entity", "entity identifier"],
    ),
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_CIN_INDIA,
        priority=Priority.HIGH,
        description="India Corporate Identity Number (CIN) — 21-char MCA format",
        sub_type="CIN_INDIA",
    ),
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_DUNS_FORMATTED,
        priority=Priority.HIGH,
        description="DUNS Number (formatted) — XX-XXX-XXXX",
        sub_type="DUNS_FORMATTED",
        context_keywords=["duns", "d-u-n-s", "dun & bradstreet", "dunsnumber"],
    ),
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_DUNS_RAW,
        priority=Priority.MEDIUM,
        description="DUNS Number (raw 9 digits)",
        sub_type="DUNS_RAW",
        context_keywords=["duns", "d-u-n-s", "dun & bradstreet"],
    ),
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_CRN_UK,
        priority=Priority.MEDIUM,
        description="UK Company Registration Number — 8 digits or 2 letters + 6 digits",
        sub_type="CRN_UK",
        context_keywords=["company number", "registration number", "companies house", "crn"],
    ),
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_CRN_GENERIC,
        priority=Priority.LOW,
        description="Generic company registration number (alphanumeric, 5–15 chars)",
        sub_type="CRN_GENERIC",
        context_keywords=[
            "registration number",
            "company reg",
            "business registration",
            "corporate id",
            "company id",
            "crn",
            "reg no",
        ],
    ),
    # Stock symbol — lowest priority, always context-gated
    RegexRule(
        entity="COMPANY_IDENTIFIER",
        pattern=_STOCK_SYMBOL,
        priority=Priority.LOW,
        description="Stock market ticker symbol (1–5 uppercase letters)",
        sub_type="STOCK_SYMBOL",
        context_keywords=[
            "ticker",
            "stock symbol",
            "stock",
            "nasdaq",
            "nyse",
            "bse",
            "nse",
            "lse",
            "listed on",
            "trading as",
        ],
    ),
]
