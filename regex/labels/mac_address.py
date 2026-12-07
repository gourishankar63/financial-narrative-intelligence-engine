"""
regex/labels/mac_address.py
────────────────────────────
Label: MAC_ADDRESS
Covers: IEEE 802 MAC addresses in colon, hyphen, and dot-separated formats
        (including Cisco EUI format).

Applied BEFORE IP_ADDRESS — MAC has a more specific pattern (6 groups of 2 hex)
that can be confused with an IPv6 segment if not consumed first.

Priority: HIGH
"""

from regex.base import Priority, RegexRule

# Standard colon or hyphen separated  AA:BB:CC:DD:EE:FF  or  AA-BB-CC-DD-EE-FF
_COLON_HYPHEN = r"\b(?:[0-9A-Fa-f]{2}[:\-]){5}[0-9A-Fa-f]{2}\b"

# Cisco dot-separated  AABB.CCDD.EEFF
_CISCO = r"\b[0-9A-Fa-f]{4}\.[0-9A-Fa-f]{4}\.[0-9A-Fa-f]{4}\b"

RULES = [
    RegexRule(
        entity="MAC_ADDRESS",
        pattern=_COLON_HYPHEN,
        priority=Priority.HIGH,
        description="MAC address (colon or hyphen separated): AA:BB:CC:DD:EE:FF",
        sub_type="MAC_COLON_HYPHEN",
    ),
    RegexRule(
        entity="MAC_ADDRESS",
        pattern=_CISCO,
        priority=Priority.HIGH,
        description="Cisco MAC address (dot-separated): AABB.CCDD.EEFF",
        sub_type="MAC_CISCO",
    ),
]
