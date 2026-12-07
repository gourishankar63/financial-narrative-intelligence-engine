"""
regex/labels/percentage.py
───────────────────────────
Label: PERCENTAGE
Covers: Percentage values in numeric and word forms.
        Used for interest rates, tax rates, discount %, ownership %, etc.

Applied AFTER MONEY (no conflict — different suffix/prefix).
Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# Numeric % — e.g. 12.5%, 0.5 %, 100%
_PERCENT_SYMBOL = r"\b\d+(?:\.\d+)?\s*%"

# Word form — e.g. 12.5 percent, 50 per cent, 100 percentage
# lower, UPPER and Title case (rule flags are not applied by the pipeline, so cases are spelled out)
_PERCENT_WORD = (
    r"\b\d+(?:\.\d+)?\s*"
    r"(?:per\s?cent(?:age)?|PER\s?CENT(?:AGE)?|Per\s?[Cc]ent(?:age)?|pct|PCT|Pct)\b"
)

# Basis points mention — e.g. 50bps, 100 bps, 25 basis points
_BPS = r"\b\d+(?:\.\d+)?\s*(?:bps|bp|basis\s+points?)\b"

RULES = [
    RegexRule(
        entity="PERCENTAGE",
        pattern=_PERCENT_SYMBOL,
        priority=Priority.MEDIUM,
        description="Percentage value with % symbol (e.g. 12.5%, 0.5 %)",
        sub_type="PERCENT_SYMBOL",
    ),
    RegexRule(
        entity="PERCENTAGE",
        pattern=_PERCENT_WORD,
        priority=Priority.MEDIUM,
        description="Percentage value in word form (e.g. 12.5 percent, 50 per cent)",
        sub_type="PERCENT_WORD",
    ),
    RegexRule(
        entity="PERCENTAGE",
        pattern=_BPS,
        priority=Priority.MEDIUM,
        description="Basis points (e.g. 50bps, 25 basis points) — used in interest rate contexts",
        sub_type="BASIS_POINTS",
    ),
]
