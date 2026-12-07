"""
regex/labels/security_identifier.py
─────────────────────────────────────
Label: SECURITY_IDENTIFIER
Covers: ISIN (ISO 6166), CUSIP, SEDOL, FIGI, Bloomberg Ticker, Reuters RIC.

All patterns are length-specific and structurally distinct.
ISIN validator uses the ISIN check-digit algorithm.

CONFLICT NOTE:
  ISIN starts with 2-letter country code (same as IBAN) but is exactly 12 chars
  while IBAN is 15–34 chars — no overlap.

Priority: HIGH
"""

from regex.base import Priority, RegexRule
from regex.validators.isin_checksum import isin_valid

# ISIN: 2-letter country + 9 alphanumeric + 1 check digit = 12 chars
_ISIN = r"\b[A-Z]{2}[A-Z0-9]{9}\d\b"

# CUSIP: 9 chars — 3-digit issuer number + 2-char issue + 1 check digit
# (can include letters in the issue type field)
_CUSIP = r"\b[0-9A-Z]{8}\d\b"

# SEDOL: 7 chars — 6 alphanumeric (no vowels in first 6) + 1 check digit
_SEDOL = r"\b[B-DF-HJ-NP-TV-Z0-9]{6}\d\b"

# FIGI: 12 chars always starting with BBG
_FIGI = r"\bBBG[A-Z0-9]{9}\b"

# Bloomberg Ticker (2–6 chars + optional space + market code)
# e.g.  AAPL US,  RELIANCE IN
_BLOOMBERG = r"\b[A-Z]{2,6}\s+(?:US|UK|IN|HK|JP|DE|FR|AU|SG|AE|CN|BR|CA)\b"

# Reuters RIC: 2–6 chars + .exchange_code
_RIC = r"\b[A-Z]{2,6}\.[A-Z]{1,4}\b"

RULES = [
    RegexRule(
        entity="SECURITY_IDENTIFIER",
        pattern=_ISIN,
        priority=Priority.HIGH,
        description="ISIN (ISO 6166) — 12-char security identifier (2-letter country + 9 alnum + check)",
        validator=isin_valid,
        sub_type="ISIN",
    ),
    RegexRule(
        entity="SECURITY_IDENTIFIER",
        pattern=_FIGI,
        priority=Priority.HIGH,
        description="FIGI (Financial Instrument Global Identifier) — BBG + 9 alphanumeric",
        sub_type="FIGI",
    ),
    RegexRule(
        entity="SECURITY_IDENTIFIER",
        pattern=_CUSIP,
        priority=Priority.HIGH,
        description="CUSIP — 9-char US/Canada security identifier",
        sub_type="CUSIP",
        context_keywords=["cusip", "security", "bond", "isin", "financial instrument"],
    ),
    RegexRule(
        entity="SECURITY_IDENTIFIER",
        pattern=_SEDOL,
        priority=Priority.HIGH,
        description="SEDOL — 7-char UK security identifier (no vowels in first 6 chars)",
        sub_type="SEDOL",
        context_keywords=["sedol", "security", "lse", "london stock exchange"],
    ),
    RegexRule(
        entity="SECURITY_IDENTIFIER",
        pattern=_BLOOMBERG,
        priority=Priority.MEDIUM,
        description="Bloomberg ticker (e.g. AAPL US, RELIANCE IN)",
        sub_type="BLOOMBERG_TICKER",
        context_keywords=["bloomberg", "ticker", "security", "equity", "stock"],
    ),
    RegexRule(
        entity="SECURITY_IDENTIFIER",
        pattern=_RIC,
        priority=Priority.MEDIUM,
        description="Reuters Instrument Code (RIC) — ticker.exchange format",
        sub_type="REUTERS_RIC",
        context_keywords=["ric", "reuters", "refinitiv", "instrument code"],
    ),
]
