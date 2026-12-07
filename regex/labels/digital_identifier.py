"""
regex/labels/digital_identifier.py
────────────────────────────────────
Label: DIGITAL_IDENTIFIER
Covers: X.509 certificate fingerprints (hex with colons), certificate serial numbers,
        digital signatures, public key identifiers.

The colon-separated hex fingerprint pattern is distinctive and unlikely to conflict
with other labels — applied HIGH priority without context requirements.

Priority: HIGH (fingerprints), MEDIUM (serial/key with context)
"""

from regex.base import Priority, RegexRule

# X.509 certificate fingerprint — hex pairs separated by colons
# SHA-1: 20 pairs (40 hex + 19 colons), SHA-256: 32 pairs
_CERT_FINGERPRINT = r"\b(?:[0-9A-Fa-f]{2}:){15,63}[0-9A-Fa-f]{2}\b"

# Certificate serial number — hex string (8–40 hex chars, optionally space/colon separated)
_CERT_SERIAL = r"\b[0-9A-Fa-f]{2}(?:[:\s][0-9A-Fa-f]{2}){3,19}\b"

# PEM block header — catches references to cert blocks in text
_PEM_HEADER = (
    r"-----BEGIN\s+(?:CERTIFICATE|RSA PRIVATE KEY|RSA PUBLIC KEY"
    r"|PUBLIC KEY|EC PRIVATE KEY|PRIVATE KEY|ENCRYPTED PRIVATE KEY"
    r"|CERTIFICATE REQUEST)-----"
)

RULES = [
    RegexRule(
        entity="DIGITAL_IDENTIFIER",
        pattern=_CERT_FINGERPRINT,
        priority=Priority.HIGH,
        description="X.509 certificate fingerprint (colon-separated hex, SHA-1 or SHA-256)",
        sub_type="CERT_FINGERPRINT",
    ),
    RegexRule(
        entity="DIGITAL_IDENTIFIER",
        pattern=_CERT_SERIAL,
        priority=Priority.MEDIUM,
        description="Certificate serial number (colon-separated hex bytes)",
        sub_type="CERT_SERIAL",
        context_keywords=["certificate", "cert", "serial", "x.509", "x509", "ssl", "tls"],
    ),
    RegexRule(
        entity="DIGITAL_IDENTIFIER",
        pattern=_PEM_HEADER,
        priority=Priority.HIGH,
        description="PEM block header (-----BEGIN CERTIFICATE----- etc.)",
        sub_type="PEM_HEADER",
        flags=0,  # case-sensitive — PEM headers are always uppercase
    ),
]
