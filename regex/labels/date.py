"""
regex/labels/date.py
─────────────────────
Label: DATE
Covers: ISO dates, US/EU/Asian formats, natural language dates.
        All date-only formats (no time component).

Applied AFTER DATETIME to avoid partial-matching inside a full timestamp.

Priority: HIGH
"""

from regex.base import Priority, RegexRule

# ISO date YYYY-MM-DD
_ISO = r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b"

# US  MM/DD/YYYY or MM/DD/YY
_US = r"\b(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12]\d|3[01])/\d{2,4}\b"

# European  DD.MM.YYYY or DD-MM-YYYY or DD/MM/YYYY
_EU_DAY = r"(?:0?[1-9]|[12]\d|3[01])"
_EU_MONTH = r"(?:0?[1-9]|1[0-2])"
_EU = (
    # Same separator twice (15.01.2024, 15-01-2024, 15/01/2024): unchanged behaviour.
    rf"\b{_EU_DAY}([./\-]){_EU_MONTH}\1\d{{2,4}}\b"
    # Mixed separators (1-07.2025): still accepted, but not when cut out of a range such as
    # "Salary 11/3-11/16" ("11/3-11") or "8/13-9/16" ("13-9/16").
    rf"|(?<!\d[./])\b{_EU_DAY}([./\-]){_EU_MONTH}(?!\2)[./\-]\d{{2,4}}\b(?![./]\d)"
)

# Asian YYYY/MM/DD or YYYY.MM.DD
_ASIAN = r"\b\d{4}[./](?:0[1-9]|1[0-2])[./](?:0[1-9]|[12]\d|3[01])\b"

# Natural  15 January 2024 / January 15, 2024 / 15-Jan-2024
_MONTH = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?"
    r"|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?"
    r"|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
)
_NAT_DMY = rf"\b(?:0?[1-9]|[12]\d|3[01])[\s\-]{_MONTH}[\s,\-]\d{{2,4}}\b"
_NAT_MDY = rf"\b{_MONTH}[\s]+(?:0?[1-9]|[12]\d|3[01])(?:st|nd|rd|th)?[,\s]+\d{{2,4}}\b"

# Compact  20240115
_COMPACT = r"\b(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\b"

RULES = [
    RegexRule(
        entity="DATE",
        pattern=_ISO,
        priority=Priority.HIGH,
        description="ISO 8601 date (YYYY-MM-DD)",
        sub_type="ISO_DATE",
    ),
    RegexRule(
        entity="DATE",
        pattern=_US,
        priority=Priority.HIGH,
        description="US date (MM/DD/YYYY or MM/DD/YY)",
        sub_type="US_DATE",
    ),
    RegexRule(
        entity="DATE",
        pattern=_EU,
        priority=Priority.HIGH,
        description="European date (DD.MM.YYYY / DD-MM-YYYY / DD/MM/YYYY)",
        sub_type="EU_DATE",
    ),
    RegexRule(
        entity="DATE",
        pattern=_ASIAN,
        priority=Priority.HIGH,
        description="Asian date (YYYY/MM/DD or YYYY.MM.DD)",
        sub_type="ASIAN_DATE",
    ),
    RegexRule(
        entity="DATE",
        pattern=_NAT_DMY,
        priority=Priority.HIGH,
        description="Natural language date DMY (15 January 2024 / 15-Jan-2024)",
        sub_type="NATURAL_DMY",
    ),
    RegexRule(
        entity="DATE",
        pattern=_NAT_MDY,
        priority=Priority.HIGH,
        description="Natural language date MDY (January 15, 2024)",
        sub_type="NATURAL_MDY",
    ),
    RegexRule(
        entity="DATE",
        pattern=_COMPACT,
        priority=Priority.MEDIUM,
        description="Compact date (YYYYMMDD)",
        sub_type="COMPACT_DATE",
        context_keywords=["date", "dob", "born", "expiry", "issued", "booking", "settlement", "value date"],
    ),
]
