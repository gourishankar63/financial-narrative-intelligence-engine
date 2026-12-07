"""
regex/labels/domain.py
───────────────────────
Label: DOMAIN
Covers: Domain names and FQDNs.

Applied LAST among network-related labels.
URL and EMAIL patterns are consumed first — leftover domain-like tokens
are caught here.

CONFLICT: A URL contains a domain. Because URL is applied first and has
HIGH priority, the full URL span is already consumed when DOMAIN fires,
so DOMAIN only catches bare domain tokens.

Priority: LOW
"""

from regex.base import Priority, RegexRule

# FQDN / domain name: one or more labels separated by dots, ending in valid TLD
# Labels: alphanumeric + hyphens (not at start/end), max 63 chars each
_DOMAIN = (
    r"\b"
    r"(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)"  # one or more sub-labels
    r"+"
    r"[a-zA-Z]{2,}\b"  # TLD
)

# Bare TLD check — prevent single-word matches that aren't domains
# e.g. "example" alone is not a domain, but "example.com" is
# This is handled structurally above (requires at least one dot).

RULES = [
    RegexRule(
        entity="DOMAIN",
        pattern=_DOMAIN,
        priority=Priority.LOW,
        description="Domain name or FQDN (e.g. example.com, mail.bank.co.uk)",
        sub_type="DOMAIN_NAME",
    ),
]
