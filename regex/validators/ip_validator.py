"""
regex/validators/ip_validator.py
─────────────────────────────────
Validates IPv4 and IPv6 addresses using Python's ipaddress module.

Usage:
    from regex.validators.ip_validator import ip_valid
    ip_valid("192.168.1.1")        # True
    ip_valid("999.999.999.999")    # False
    ip_valid("::1")                # True
"""

import ipaddress


def ip_valid(value: str) -> bool:
    """Returns True if value is a syntactically valid IPv4 or IPv6 address."""
    try:
        ipaddress.ip_address(value.strip())
        return True
    except ValueError:
        return False
