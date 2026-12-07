"""
regex/labels/phone_number.py
─────────────────────────────
Label: PHONE_NUMBER
Covers: Mobile, landline, fax, WhatsApp numbers in international formats.
        E.164 and common regional formats (US, UK, India, etc.).

Applied AFTER URL and EMAIL to avoid sub-matching phone-like substrings in those spans.

Priority: MEDIUM
"""

from regex.base import Priority, RegexRule

# E.164 international format: + followed by 7–15 digits
_E164 = r"\+[1-9]\d{6,14}\b"

# International with separators: +CC (AAA) BBB-BBBB or similar
# Allows spaces, hyphens, dots, parentheses as separators
_INTL_FORMATTED = (
    r"\+?"
    r"(?:\d{1,3}[-.\s]?)?"  # country code optional
    r"(?:\(?\d{1,4}\)?[-.\s]?)"  # area code
    r"\d{3,4}"
    r"[-.\s]?"
    r"\d{3,4}"
    r"(?:[-.\s]?\d{1,9})?"  # extension optional
    r"\b"
)

# India: 10-digit mobile starting with 6-9 (without country code)
_INDIA_MOBILE = r"\b[6-9]\d{9}\b"

# US: (NXX) NXX-XXXX or NXX-NXX-XXXX
_US_PHONE = (
    r"\b"
    r"(?:1[-.\s]?)?"
    r"\(?\d{3}\)?[-.\s]?"
    r"\d{3}[-.\s]?"
    r"\d{4}"
    r"\b"
)

RULES = [
    RegexRule(
        entity="PHONE_NUMBER",
        pattern=_E164,
        priority=Priority.MEDIUM,
        description="E.164 international phone number (+CC XXXXXXX, 7–15 digits)",
        sub_type="E164",
    ),
    RegexRule(
        entity="PHONE_NUMBER",
        pattern=_INDIA_MOBILE,
        priority=Priority.MEDIUM,
        description="India mobile number (10 digits starting with 6–9)",
        sub_type="INDIA_MOBILE",
        context_keywords=["phone", "mobile", "tel", "contact", "whatsapp", "call"],
    ),
    RegexRule(
        entity="PHONE_NUMBER",
        pattern=_US_PHONE,
        priority=Priority.MEDIUM,
        description="US phone number (NXX-NXX-XXXX format, optional country code 1)",
        sub_type="US_PHONE",
        context_keywords=["phone", "mobile", "tel", "fax", "contact", "call"],
    ),
    RegexRule(
        entity="PHONE_NUMBER",
        pattern=_INTL_FORMATTED,
        priority=Priority.LOW,
        description="International phone number with separators (generic format)",
        sub_type="INTL_FORMATTED",
        context_keywords=["phone", "mobile", "tel", "fax", "contact", "whatsapp", "landline"],
    ),
]
