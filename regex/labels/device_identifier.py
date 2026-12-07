"""
regex/labels/device_identifier.py
───────────────────────────────────
Label: DEVICE_IDENTIFIER
Covers: IMEI (International Mobile Equipment Identity),
        IMSI (International Mobile Subscriber Identity),
        and generic device IDs.

Both IMEI and IMSI are 14–15 digit numbers — highly ambiguous without context.
Strategy: context keywords are REQUIRED + Luhn validator for IMEI.

Priority: HIGH (with context + validator)
"""

from regex.base import Priority, RegexRule
from regex.validators.luhn import luhn_valid

# IMEI: exactly 15 digits (Luhn-valid)
_IMEI = r"\b\d{15}\b"

# IMSI: 14–15 digits (MCC 3 digits + MNC 2–3 digits + MSIN 9–10 digits)
_IMSI = r"\b\d{14,15}\b"

# Advertising ID (UUID format — also matched by UUID rules)
_ADID = r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"

RULES = [
    RegexRule(
        entity="DEVICE_IDENTIFIER",
        pattern=_IMEI,
        priority=Priority.HIGH,
        description="IMEI — 15-digit International Mobile Equipment Identity (Luhn-valid)",
        validator=luhn_valid,
        sub_type="IMEI",
        context_keywords=["imei", "device imei", "mobile imei", "equipment identity", "device id"],
    ),
    RegexRule(
        entity="DEVICE_IDENTIFIER",
        pattern=_IMSI,
        priority=Priority.HIGH,
        description="IMSI — 14–15 digit International Mobile Subscriber Identity",
        sub_type="IMSI",
        context_keywords=["imsi", "subscriber identity", "sim", "mcc", "mnc"],
    ),
    RegexRule(
        entity="DEVICE_IDENTIFIER",
        pattern=_ADID,
        priority=Priority.MEDIUM,
        description="Advertising ID / Device ID (UUID format)",
        sub_type="ADVERTISING_ID",
        context_keywords=["advertising id", "adid", "idfa", "gaid", "device id", "android id"],
    ),
]
