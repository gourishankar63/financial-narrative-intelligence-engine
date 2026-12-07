"""
regex/labels/email.py
──────────────────────
Label: EMAIL
Covers: RFC 5321/5322-compliant email addresses.

Applied BEFORE DOMAIN — email contains a domain part (user@domain.tld)
and must be consumed first.

Priority: HIGH
"""

from regex.base import Priority, RegexRule

# RFC 5321 local part: printable chars excluding @, plus quoted strings
# Domain part: labels separated by dots, ending in TLD (2+ chars)
_EMAIL = (
    r"\b"
    r"[a-zA-Z0-9]"  # start with alnum
    r"[a-zA-Z0-9._%+\-]{0,63}"  # local part chars
    r"@"
    r"(?:[a-zA-Z0-9\-]{1,63}\.){1,8}"  # domain labels
    r"[a-zA-Z]{2,}\b"  # TLD
)

RULES = [
    RegexRule(
        entity="EMAIL",
        pattern=_EMAIL,
        priority=Priority.HIGH,
        description="RFC 5321/5322 email address (user@domain.tld)",
        sub_type="EMAIL_ADDRESS",
    ),
]
