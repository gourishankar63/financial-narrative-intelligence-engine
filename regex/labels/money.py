"""
regex/labels/money.py
──────────────────────
Label: MONEY
Covers: Monetary amounts with currency symbols or ISO 4217 currency codes.
        Handles thousands separators (commas), decimal points, and varied formats.

        Number styles: US/UK 1,234.56 · India 12,50,000.00 · Europe 1.234,56 /
        1 234,56 · Switzerland 1'234.56 · plain 50000 / 50000,00.

Applied AFTER date/time/crypto to avoid grabbing numbers from those contexts.
Priority: MEDIUM

Rules are case-sensitive (flags=re.UNICODE), matching predict.py, which ignores
rule.flags. Lowercase / TitleCase ISO codes only match with a grouped amount, so
words like "try" / "php" never match; currency words and "Rs" are case-insensitive
via inline (?i:...).
"""

import re

from regex.base import Priority, RegexRule

# Common currency symbols
_SYMBOLS = r"[£$€¥₹₽₿¢₦₩₺₴₱₡₲₵฿₭₪]"

# ISO 4217 currency codes (top 50 + India + others)
_ISO_CODES = (
    r"(?:USD|EUR|GBP|JPY|CHF|AUD|CAD|CNY|HKD|NZD"
    r"|SEK|NOK|DKK|SGD|MXN|ZAR|BRL|INR|RUB|KRW"
    r"|TRY|SAR|AED|MYR|THB|IDR|PHP|CZK|PLN|HUF"
    r"|ILS|CLP|COP|PEN|ARS|VND|NGN|EGP|PKR|BDT"
    r"|UAH|KZT|QAR|KWD|OMR|BHD|JOD|LKR|MMK|TWD)"
)

# Amount styles with thousands grouping (tried before the plain form)
_GROUPED = (
    r"\d{1,2}(?:,\d{2})+,\d{3}(?:\.\d{1,4})?"  # India      12,50,000.00
    r"|\d{1,3}(?:,\d{3})+(?:\.\d{1,4})?"  # US / UK    1,234,567.89
    r"|\d{1,3}(?:'\d{3})+(?:\.\d{1,4})?"  # Swiss      1'234'567.89
    r"|\d{1,3}(?:\.\d{3})+(?:,\d{1,4})?"  # Europe     1.234.567,89
    r"|\d{1,3}(?: \d{3})+[.,]\d{1,4}"  # Space      1 234,56 (decimals required, so "500 100 PCS" is not merged)
    r"|\d{1,3}(?:, \d{3})+(?:\.\d{2})?"  # Comma+space 299, 716.00 / 290, 000 (seen in remittances)
)
_PLAIN = r"\d{1,15}(?:[.,]\d{1,4})?"  # 50000 / 50000.00 / 50000,00

# Must not start or stop in the middle of a number, time or date (10:30, 12/05/2026, 2026-03-05),
# a "6, 472" style number, or a hyphenated code (LTD-1). Better no match than a partial value.
_START = r"(?<![\w.,'])(?<!\d[:/-])(?<!\d, )(?<![A-Za-z0-9]-)"
_END = r"(?![.,']?\d)(?![:/-]\d)(?!, \d)"
# Thousand / million / billion shorthand  e.g. $730K, USD 5M, INR 2BN
_MULTIPLIER = r"(?:(?:[Kk]|MN|BN|M)(?![A-Za-z0-9]))?"
_AMOUNT = rf"(?:{_GROUPED}|{_PLAIN}){_END}{_MULTIPLIER}"

# Indian "Rs": needs a dot (Rs. 500), a grouped amount (Rs 1,25,000) or a /- suffix (Rs 500/-),
# so "RS 232 CABLE" (serial port) is not money
_RS = (
    rf"(?<![A-Za-z])(?i:rs)"
    rf"(?:\.\s*(?:{_AMOUNT})|\s*(?:{_GROUPED}){_END}|\s*(?:{_PLAIN}){_END}(?=/-))"
    r"(?:/-)?"
)

# Currency symbol or Rs BEFORE amount  e.g. $1,234.56  ₹50,000  Rs. 50,000/-
_SYMBOL_PREFIX = rf"(?:{_SYMBOLS})\s*(?:{_AMOUNT})|{_RS}"

# Codes that are also English words ("TRY 1,000 TIMES", "500 CAD DRAWINGS", "10 PEN DRIVES").
# They count as money only with 2 decimals (CAD 78.00) or right after a money word (FEE CAD22).
_WORD_CODES = r"(?:TRY|PHP|CAD|PEN|COP)"
_CODES = rf"(?!{_WORD_CODES}(?![A-Za-z])){_ISO_CODES}"
_HAS_DECIMALS = r"(?<=[.,]\d\d)"
_MONEY_WORD_BEFORE = (
    "(?:"
    + "|".join(
        rf"(?<=(?<![A-Za-z]){word}{sep})"
        for word in (
            "FEE",
            "FEES",
            "AMOUNT",
            "AMT",
            "PAY",
            "PAYMENT",
            "PAID",
            "TOTAL",
            "SETTLEMENT",
            "CHARGES",
            "BALANCE",
        )
        for sep in (" ", ": ", ":", " : ")
    )
    + r"|(?<=@ )|(?<=@))"
)

# Lowercase / TitleCase codes (inr 25,000) need a grouped amount, so "php 7.4" never matches;
# English-word codes stay uppercase-only
_ANYCASE_CODES = rf"(?!(?i:{_WORD_CODES})\b)(?i:{_ISO_CODES})"

# ISO code BEFORE amount  e.g. USD 1,234.56  INR 50,000  inr 25,000  CAD 78.00  FEE CAD22
# The code must stand alone: "...FT03USD50" is a reference, and in "765432EUR 77123" EUR belongs to 765432.
_CODE_PREFIX = (
    rf"(?<![A-Za-z0-9])(?:(?:{_CODES})\s+|(?:{_CODES})(?=\d))"
    rf"(?:{_AMOUNT})"
    rf"|(?<![A-Za-z0-9]){_ANYCASE_CODES}\s+(?:{_GROUPED}){_END}"
    rf"|(?<![A-Za-z0-9]){_WORD_CODES}\s*(?:{_AMOUNT}){_HAS_DECIMALS}"
    rf"|{_MONEY_WORD_BEFORE}{_WORD_CODES}\s*(?:{_AMOUNT})"
)


# Amount AFTER ISO code  e.g. 1,234.56 USD  500USD  1.234.567,89 EUR  25,000 inr  78.00 CAD
# At most one space before the code. With a space, the code must not be followed by its own amount
# ("VAL 11182025 USD 721168.81": USD belongs to 721168.81, not to the date).
def _suffix(codes: str) -> str:
    return rf"(?:{codes}\b| {codes}\b(?!\s*\d))"


_CODE_SUFFIX = (
    rf"{_START}(?:{_AMOUNT}){_suffix(_CODES)}"
    rf"|{_START}(?:{_GROUPED}){_END}{_suffix(_ANYCASE_CODES)}"
    rf"|{_START}(?:{_AMOUNT}){_HAS_DECIMALS}{_suffix(_WORD_CODES)}"
    rf"|{_MONEY_WORD_BEFORE}(?:{_AMOUNT}){_suffix(_WORD_CODES)}"
)

# Named currency (words, any case)  e.g. 1000 Dollars, 50 EUROS, 10000 rupees
_NAMED = (
    rf"{_START}(?:{_AMOUNT})"
    r"\s+"
    r"(?i:dollars?|euros?|pounds?|rupees?|yen|yuan|roubles?|francs?|krona|kronor|pesos?|reais?)\b"
)

_FLAGS = re.UNICODE

RULES = [
    RegexRule(
        entity="MONEY",
        pattern=_SYMBOL_PREFIX,
        priority=Priority.MEDIUM,
        description="Monetary amount with currency symbol or Rs prefix (e.g. $1,234.56, ₹50,000, Rs. 50,000/-)",
        flags=_FLAGS,
        sub_type="SYMBOL_AMOUNT",
    ),
    RegexRule(
        entity="MONEY",
        pattern=_CODE_PREFIX,
        priority=Priority.MEDIUM,
        description="Monetary amount with ISO 4217 currency code prefix (e.g. USD 1,234.56, USD50000)",
        flags=_FLAGS,
        sub_type="CODE_AMOUNT",
    ),
    RegexRule(
        entity="MONEY",
        pattern=_CODE_SUFFIX,
        priority=Priority.MEDIUM,
        description="Monetary amount with ISO 4217 currency code suffix (e.g. 1,234.56 USD)",
        flags=_FLAGS,
        sub_type="AMOUNT_CODE",
    ),
    RegexRule(
        entity="MONEY",
        pattern=_NAMED,
        priority=Priority.MEDIUM,
        description="Monetary amount with named currency (e.g. 1000 Dollars, 50 Euros)",
        flags=_FLAGS,
        sub_type="NAMED_AMOUNT",
    ),
]
