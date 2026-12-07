"""
regex/labels/vehicle_identifier.py
────────────────────────────────────
Label: VEHICLE_IDENTIFIER
Covers: Vehicle Registration Numbers (multi-country) and Railway Wagon Numbers.

Vehicle plates have country-specific formats. Patterns cover the major formats.
Railway wagon numbers have a more standardized structure.

Priority: HIGH (highly structured country formats), MEDIUM (generic with context)
"""

from regex.base import Priority, RegexRule

# ─── India ────────────────────────────────────────────────────────────────────
# State code (2 alpha) + district code (2 digits) + series (1-2 alpha) + number (4 digits)
# e.g. MH12AB1234, KA05MN9999, DL8CAB1234
_VIN_INDIA = r"\b[A-Z]{2}\d{2}[A-Z]{1,2}\d{4}\b"

# ─── UK ──────────────────────────────────────────────────────────────────────
# Current: AB12 ABC (2 letters + 2 digits + space + 3 letters)
# Old: ABC 1234D
_VIN_UK_CURRENT = r"\b[A-Z]{2}\d{2}\s?[A-Z]{3}\b"
_VIN_UK_OLD = r"\b[A-Z]{1,3}\d{1,4}[A-Z]?\b"

# ─── USA ─────────────────────────────────────────────────────────────────────
# US plates vary by state: 1-7 alphanumeric chars. Use context.
_VIN_US = r"\b[A-Z0-9]{2,7}\b"

# ─── Germany ─────────────────────────────────────────────────────────────────
# City code (1-3 alpha) + hyphen + 1-2 alpha + 1-4 digits + optional E (electric)
_VIN_DE = r"\b[A-Z]{1,3}[\-][A-Z]{1,2}\d{1,4}[E]?\b"

# ─── Railway Wagon Number ─────────────────────────────────────────────────────
# UIC format: 2-digit type + 2-digit country + 7 digits + check digit = 12 chars
# Or simpler national formats
_RAILWAY_UIC = r"\b\d{2}[\s\-]?\d{2}[\s\-]?\d{7}[\s\-]?\d\b"
_RAILWAY_GENERIC = r"\b[A-Z]{0,2}\d{6,10}\b"

# ─── Generic vehicle registration ─────────────────────────────────────────────
_VIN_GENERIC = r"\b[A-Z0-9]{2,4}[\s\-]?[A-Z0-9]{2,4}[\s\-]?[A-Z0-9]{1,4}\b"

RULES = [
    # Country-specific — structured enough not to need context
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_VIN_INDIA,
        priority=Priority.HIGH,
        description="India vehicle registration (e.g. MH12AB1234, KA05MN9999)",
        sub_type="VIN_INDIA",
    ),
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_VIN_UK_CURRENT,
        priority=Priority.HIGH,
        description="UK vehicle registration current format (e.g. AB12 ABC)",
        sub_type="VIN_UK_CURRENT",
        context_keywords=["vehicle", "registration", "reg number", "number plate", "licence plate"],
    ),
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_VIN_DE,
        priority=Priority.HIGH,
        description="Germany vehicle registration (e.g. M-AB1234, B-XY999)",
        sub_type="VIN_DE",
        context_keywords=["vehicle", "registration", "kfz", "kennzeichen", "license plate"],
    ),
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_RAILWAY_UIC,
        priority=Priority.HIGH,
        description="UIC railway wagon number (12-digit with type/country codes)",
        sub_type="RAILWAY_UIC",
        context_keywords=["wagon", "railway wagon", "rail wagon", "wagon number", "uic", "freight wagon"],
    ),
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_RAILWAY_GENERIC,
        priority=Priority.MEDIUM,
        description="Generic railway wagon number (6–10 digits with optional prefix)",
        sub_type="RAILWAY_GENERIC",
        context_keywords=["wagon", "wagon number", "railway wagon", "rail car", "freight car", "wagon no"],
    ),
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_VIN_US,
        priority=Priority.LOW,
        description="US vehicle license plate (1–7 alphanumeric, state-specific formats)",
        sub_type="VIN_US",
        context_keywords=[
            "license plate",
            "number plate",
            "vehicle registration",
            "plate number",
            "vehicle reg",
            "license number",
        ],
    ),
    RegexRule(
        entity="VEHICLE_IDENTIFIER",
        pattern=_VIN_GENERIC,
        priority=Priority.LOW,
        description="Generic vehicle registration number (alphanumeric with separators)",
        sub_type="VIN_GENERIC",
        context_keywords=[
            "vehicle registration",
            "registration number",
            "number plate",
            "license plate",
            "vehicle number",
            "reg no",
            "reg number",
        ],
    ),
]
