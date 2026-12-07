"""
regex/labels/url.py
────────────────────
Label: URL
Covers: HTTP, HTTPS, FTP URLs including full path, query string, fragment.

Applied BEFORE DOMAIN and EMAIL — a URL contains a domain and must be
consumed first so the domain portion is not double-labelled.

Priority: HIGH
"""

from regex.base import Priority, RegexRule

# Captures scheme://host[/path][?query][#fragment]
# Deliberately permissive on path chars to catch URLs in financial documents.
_URL = (
    r"\b(?:https?|ftp)://"  # scheme
    r"(?:[a-zA-Z0-9\-._~:/?#\[\]@!$&'()*+,;=%]+)"  # authority + path + query + fragment
    r"(?<![.,])"  # negative lookbehind: don't eat trailing punctuation
)

RULES = [
    RegexRule(
        entity="URL",
        pattern=_URL,
        priority=Priority.HIGH,
        description="HTTP, HTTPS, or FTP URL (full URL including path and query string)",
        sub_type="HTTP_URL",
    ),
]
