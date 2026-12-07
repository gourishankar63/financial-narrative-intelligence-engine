"""
regex/labels/time_.py
──────────────────────
Label: TIME
Covers: 12-hour / 24-hour time, with optional seconds, fractional seconds,
        and timezone indicators (UTC, GMT, ±HH:MM, Z).

Applied AFTER DATETIME to avoid sub-matching inside a full timestamp.

Priority: HIGH
"""

from regex.base import Priority, RegexRule

# Both rules never return a piece cut out of a longer time: no start right after "digit:"
# ("15:30" inside "2:15:30") and no stop right before ":digit" / ".digit" ("01:30" in "01:30:45A.M.").

# 24-hour  HH:MM[:SS[.frac]][Z|+HH:MM|UTC|GMT|IST ...]
# A 1-digit hour is only accepted with seconds (2:15:30), so "John 3:16" / "1:50" stay out.
_24H = (
    r"(?<!\d:)\b(?:"
    r"(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d(?:\.\d{1,9})?)?"  # HH:MM[:SS[.frac]]
    r"|\d:[0-5]\d:[0-5]\d(?:\.\d{1,9})?"  # H:MM:SS[.frac]
    r")"
    r"(?:\s*(?:SERVERTIME|Z|UTC|GMT|IST|EST|PST|CST|MST|CET|EET"  # named TZ / suffix
    r"|[A-Z]{2,5}|[+-](?:[01]\d|2[0-3]):?[0-5]\d))?\b"  # offset TZ
    r"(?![:.]\d)"
)

# 12-hour  HH:MM[:SS[.frac]] AM/PM or A.M./P.M., with an optional time zone (5:00 P.M. ET)
_12H = (
    r"(?<!\d:)\b(?:0?[1-9]|1[0-2]):[0-5]\d"
    r"(?::[0-5]\d(?:\.\d{1,9})?)?"
    r"\s*(?:[AaPp][Mm]\b|[AaPp]\.[Mm]\.(?![A-Za-z]))"
    r"(?:\s?(?:ET|EST|EDT|CST|CDT|MST|MDT|PST|PDT|GMT|UTC|IST|BST|CET|CEST|EET|SGT|HKT|JST|AEST)\b)?"  # zone
)

RULES = [
    RegexRule(
        entity="TIME",
        pattern=_24H,
        priority=Priority.HIGH,
        description="24-hour time with optional seconds and timezone (HH:MM[:SS][TZ])",
        sub_type="TIME_24H",
    ),
    RegexRule(
        entity="TIME",
        pattern=_12H,
        priority=Priority.HIGH,
        description="12-hour time with AM/PM (HH:MM[:SS] AM/PM)",
        sub_type="TIME_12H",
    ),
]
