"""
regex/labels/datetime_.py
──────────────────────────
Label: DATETIME
Covers: ISO 8601 timestamps, RFC 2822, common datetime strings.

Applied FIRST among date/time labels to consume the full timestamp span
before DATE or TIME rules fire on sub-matches.

Priority: HIGH (applied before DATE and TIME)
"""

from regex.base import Priority, RegexRule

# ─── ISO 8601 — the gold standard ────────────────────────────────────────────
# e.g.  2024-01-15T08:30:00Z
#       2024-01-15T08:30:00.123+05:30
#       2024-01-15 08:30:00
_ISO_8601 = (
    r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"  # YYYY-MM-DD
    r"[T ]"  # separator
    r"(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d(?:\.\d{1,9})?)?"  # HH:MM[:SS[.frac]]
    r"(?:Z|[+-](?:[01]\d|2[0-3]):?(?:[0-5]\d))?\b"  # timezone
)

# ─── US datetime  e.g. 01/15/2024 08:30 AM ───────────────────────────────────
_US_DATETIME = (
    r"\b(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12]\d|3[01])/\d{4}"
    r"[ ,T]+"
    r"(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?:\s*[AaPp][Mm])?\b"
)

# ─── European datetime  e.g. 15.01.2024 08:30 ───────────────────────────────
_EU_DATETIME = (
    r"\b(?:0?[1-9]|[12]\d|3[01])\.(?:0?[1-9]|1[0-2])\.\d{4}"
    r"[ ,T]+"
    r"(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b"
)

# ─── Natural language  e.g. 15 January 2024, 08:30 ──────────────────────────
_NATURAL_DATETIME = (
    r"\b(?:0?[1-9]|[12]\d|3[01])\s+"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?"
    r"|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}[,\s]+"
    r"(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b"
)

RULES = [
    RegexRule(
        entity="DATETIME",
        pattern=_ISO_8601,
        priority=Priority.HIGH,
        description="ISO 8601 datetime with optional timezone (YYYY-MM-DDTHH:MM:SS±HH:MM)",
        sub_type="ISO_8601",
    ),
    RegexRule(
        entity="DATETIME",
        pattern=_US_DATETIME,
        priority=Priority.HIGH,
        description="US-format datetime (MM/DD/YYYY HH:MM AM/PM)",
        sub_type="US_DATETIME",
    ),
    RegexRule(
        entity="DATETIME",
        pattern=_EU_DATETIME,
        priority=Priority.HIGH,
        description="European datetime (DD.MM.YYYY HH:MM)",
        sub_type="EU_DATETIME",
    ),
    RegexRule(
        entity="DATETIME",
        pattern=_NATURAL_DATETIME,
        priority=Priority.HIGH,
        description="Natural language datetime (15 January 2024, 08:30)",
        sub_type="NATURAL_DATETIME",
    ),
]
