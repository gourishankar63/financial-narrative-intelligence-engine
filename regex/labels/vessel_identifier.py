"""
regex/labels/vessel_identifier.py
───────────────────────────────────
Label: VESSEL_IDENTIFIER
Covers: IMO Number, MMSI (Maritime Mobile Service Identity), Vessel Call Sign.

IMO prefix makes it highly specific.
MMSI (9 digits) and Call Sign require context keywords.

Priority: HIGH
"""

from regex.base import Priority, RegexRule

# IMO Number: "IMO" prefix + 7 digits (includes check digit)
_IMO = r"\bIMO[\s\-]?\d{7}\b"

# MMSI: exactly 9 digits (maritime mobile service identity)
_MMSI = r"\b\d{9}\b"

# Vessel Call Sign: 1–2 letters + optional digits + 2–4 letters
# e.g. VRMG, 9V8888, KLAB, A8L3, etc.
_CALL_SIGN = r"\b[A-Z]{1,2}\d?[A-Z]{2,4}\b"

RULES = [
    RegexRule(
        entity="VESSEL_IDENTIFIER",
        pattern=_IMO,
        priority=Priority.HIGH,
        description="IMO vessel number — 'IMO' prefix + 7 digits",
        sub_type="IMO_NUMBER",
    ),
    RegexRule(
        entity="VESSEL_IDENTIFIER",
        pattern=_MMSI,
        priority=Priority.MEDIUM,
        description="MMSI (Maritime Mobile Service Identity) — 9 digits",
        sub_type="MMSI",
        context_keywords=["mmsi", "vessel", "ship", "maritime", "ais", "vessel id"],
    ),
    RegexRule(
        entity="VESSEL_IDENTIFIER",
        pattern=_CALL_SIGN,
        priority=Priority.MEDIUM,
        description="Vessel call sign (ITU radio call sign)",
        sub_type="VESSEL_CALL_SIGN",
        context_keywords=["call sign", "callsign", "vessel call", "ship call", "radio sign"],
    ),
]
