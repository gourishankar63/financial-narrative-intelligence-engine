"""
regex/labels/hs_code.py
────────────────────────
Label: HS_CODE
Covers: Harmonized System (HS) Codes used in trade finance / customs.

Format: 4-digit chapter.heading + 2-digit subheading + optional 2–4 digit national suffixes
e.g. 8471.30, 8471.30.10, 0901.21.00.00

The dotted format is fairly specific; the raw 6–10 digit form needs context.
Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# Dotted HS code: 4 digits + dot + 2 digits + optional dot + 2–4 more digits
_HS_DOTTED = r"\b\d{4}\.\d{2}(?:\.\d{2,4})?\b"

# Raw 6–10 digit numeric (without dots) — requires context keywords
_HS_RAW = r"\b\d{6,10}\b"

RULES = [
    RegexRule(
        entity="HS_CODE",
        pattern=_HS_DOTTED,
        priority=Priority.MEDIUM,
        description="HS Code in dotted format (e.g. 8471.30 or 8471.30.10)",
        sub_type="HS_DOTTED",
        context_keywords=["hs code", "hts", "harmonized", "tariff", "customs", "hs", "hs#", "hs no"],
    ),
    RegexRule(
        entity="HS_CODE",
        pattern=_HS_RAW,
        priority=Priority.LOW,
        description="HS Code as raw 6–10 digit number",
        sub_type="HS_RAW",
        context_keywords=["hs code", "hts code", "harmonized system", "tariff code", "customs code", "commodity code"],
    ),
]
