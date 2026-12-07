"""
regex/labels/ip_address.py
───────────────────────────
Label: IP_ADDRESS
Covers: IPv4 (with octet range validation) and IPv6 (full and compressed).

Applied AFTER MAC_ADDRESS.

Validator: ipaddress.ip_address() for accurate range checking.
Priority: HIGH
"""

from regex.base import Priority, RegexRule
from regex.validators.ip_validator import ip_valid

# IPv4: four octets 0–255, strict range
_IPV4 = (
    r"\b"
    r"(?:25[0-5]|2[0-4]\d|[01]?\d\d?)"
    r"(?:\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)){3}"
    r"\b"
)

# IPv6 full form  2001:0db8:85a3:0000:0000:8a2e:0370:7334
_IPV6_FULL = r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b"

# IPv6 compressed (::)  with optional trailing sections
_IPV6_COMPRESSED = (
    r"\b(?:[0-9a-fA-F]{1,4}:){1,7}:"
    r"|::(?:[0-9a-fA-F]{1,4}:){0,6}[0-9a-fA-F]{1,4}"
    r"|(?:[0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}"
    r"|(?:[0-9a-fA-F]{1,4}:){1,5}(?::[0-9a-fA-F]{1,4}){1,2}"
    r"|(?:[0-9a-fA-F]{1,4}:){1,4}(?::[0-9a-fA-F]{1,4}){1,3}"
    r"|(?:[0-9a-fA-F]{1,4}:){1,3}(?::[0-9a-fA-F]{1,4}){1,4}"
    r"|(?:[0-9a-fA-F]{1,4}:){1,2}(?::[0-9a-fA-F]{1,4}){1,5}"
    r"|[0-9a-fA-F]{1,4}:(?::[0-9a-fA-F]{1,4}){1,6}"
    r"|::(?:ffff(?::0{1,4})?:)?(?:25[0-5]|2[0-4]\d|[01]?\d\d?)"
    r"(?:\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)){3}"
    r"|(?:[0-9a-fA-F]{1,4}:){1,4}:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)"
    r"(?:\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)){3}\b"
)

RULES = [
    RegexRule(
        entity="IP_ADDRESS",
        pattern=_IPV4,
        priority=Priority.HIGH,
        description="IPv4 address (0.0.0.0 – 255.255.255.255)",
        validator=ip_valid,
        sub_type="IPV4",
    ),
    RegexRule(
        entity="IP_ADDRESS",
        pattern=_IPV6_FULL,
        priority=Priority.HIGH,
        description="IPv6 full address (8 groups of 4 hex digits)",
        validator=ip_valid,
        sub_type="IPV6_FULL",
    ),
    RegexRule(
        entity="IP_ADDRESS",
        pattern=_IPV6_COMPRESSED,
        priority=Priority.HIGH,
        description="IPv6 compressed address (with :: notation)",
        validator=ip_valid,
        sub_type="IPV6_COMPRESSED",
    ),
]
