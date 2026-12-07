"""
regex/labels/network_identifier.py
────────────────────────────────────
Label: NETWORK_IDENTIFIER
Covers: ASN (Autonomous System Number), port numbers, hostname patterns,
        network session IDs.

ASN is the most specific pattern (AS prefix).
Port numbers and session IDs require context keywords.
Hostnames overlap with DOMAIN — applied AFTER DOMAIN.

Priority: MEDIUM (ASN), LOW (port/session)
"""

from regex.base import Priority, RegexRule

# ASN: AS or ASN prefix + 1–10 digits
_ASN = r"\bAS[N]?\d{1,10}\b"

# TCP/UDP port number: 1–65535
_PORT_NUM = r"(?:[1-9]\d{0,3}|[1-5]\d{4}|6[0-4]\d{3}|65[0-4]\d{2}|655[0-2]\d|6553[0-5])"
_PORT = rf"\b{_PORT_NUM}\b"

# Port number written right after the word "port" ("PORT 8080", "Port: 443", "port=22").
# In payment text "port" nearby usually means a seaport or sits inside report/import/transport,
# so a bare "port" anywhere in the context window is not enough on its own.
_PORT_AFTER_WORD = (
    "(?:"
    + "|".join(rf"(?<=\b{w}{sep})" for w in ("port", "Port", "PORT") for sep in (" ", ":", ": ", "=", "# ", " #"))
    + rf"){_PORT_NUM}\b"
)

# Network session ID (hex UUID-like or alphanumeric)
_SESSION_ID = r"\b[a-fA-F0-9]{8,32}\b"

# User-Agent string hint (partial — starts with known UA markers)
_UA_HINT = (
    r"(?:Mozilla|AppleWebKit|Chrome|Safari|Firefox|Edge|Gecko|Opera|Trident)"
    r"/[\d.]+"
)

RULES = [
    RegexRule(
        entity="NETWORK_IDENTIFIER",
        pattern=_ASN,
        priority=Priority.MEDIUM,
        description="Autonomous System Number (ASN) — AS/ASN prefix + digits (e.g. AS15169)",
        sub_type="ASN",
    ),
    RegexRule(
        entity="NETWORK_IDENTIFIER",
        pattern=_PORT_AFTER_WORD,
        priority=Priority.LOW,
        description="Network port number right after the word 'port' (PORT 8080, Port: 443)",
        sub_type="PORT",
    ),
    RegexRule(
        entity="NETWORK_IDENTIFIER",
        pattern=_PORT,
        priority=Priority.LOW,
        description="Network port number (1–65535) near a network keyword",
        sub_type="PORT",
        # No bare "port" / "sport": as substrings they fire inside report, import, transport, passport.
        context_keywords=["tcp", "udp", "listen", "bind", "source port", "dest port", "dport"],
    ),
    RegexRule(
        entity="NETWORK_IDENTIFIER",
        pattern=_SESSION_ID,
        priority=Priority.LOW,
        description="Network session ID (hex alphanumeric, 8–32 chars)",
        sub_type="SESSION_ID",
        context_keywords=["session id", "session", "network session", "cookie id", "cookie", "netsession"],
    ),
    RegexRule(
        entity="NETWORK_IDENTIFIER",
        pattern=_UA_HINT,
        priority=Priority.MEDIUM,
        description="User-Agent string marker (Mozilla, Chrome, Safari, etc.)",
        sub_type="USER_AGENT",
        context_keywords=["user-agent", "user agent", "ua", "browser", "http header"],
    ),
]
