"""
regex/labels/geo_coordinate.py
────────────────────────────────
Label: GEO_COORDINATE
Covers: Decimal degree pairs (lat, lon), DMS (degrees-minutes-seconds),
        and labeled coordinate formats.

Validator: range check — latitude [-90, 90], longitude [-180, 180].
Priority: MEDIUM
"""

from regex.base import Priority, RegexRule


def _geo_pair_valid(value: str) -> bool:
    """Validate that a decimal lat,lon pair is within valid geographic range."""
    import re

    m = re.search(r"([-+]?\d+\.?\d*)[,\s]+([-+]?\d+\.?\d*)", value)
    if not m:
        return False
    try:
        lat, lon = float(m.group(1)), float(m.group(2))
        return -90 <= lat <= 90 and -180 <= lon <= 180
    except ValueError:
        return False


# Decimal degree pair: lat, lon — e.g. 12.9716,77.5946 or -33.868820, 151.209290
_DECIMAL_PAIR = (
    r"[-+]?(?:[0-8]?\d(?:\.\d+)?|90(?:\.0+)?)"  # latitude -90 to +90
    r"\s*,\s*"
    r"[-+]?(?:1[0-7]\d(?:\.\d+)?|[0-9]?\d(?:\.\d+)?|180(?:\.0+)?)"  # longitude
)

# DMS format: 48°51'24.0"N, 2°21'08.0"E
_DMS = (
    r"\d{1,3}°\d{1,2}[′'](?:\d{1,2}(?:\.\d+)?[″\"]?)?\s*[NSns]"
    r"[\s,]+"
    r"\d{1,3}°\d{1,2}[′'](?:\d{1,2}(?:\.\d+)?[″\"]?)?\s*[EWew]"
)

# Labeled lat/lon: "lat: 12.97 lon: 77.59" or "latitude 40.7128, longitude -74.0060"
_LABELED = (
    r"\b(?:lat(?:itude)?)\s*[:=]?\s*[-+]?\d{1,2}(?:\.\d+)?"
    r"[\s,]+"
    r"(?:lon(?:gitude)?|lng)\s*[:=]?\s*[-+]?\d{1,3}(?:\.\d+)?\b"
)

RULES = [
    RegexRule(
        entity="GEO_COORDINATE",
        pattern=_LABELED,
        priority=Priority.MEDIUM,
        description="Labeled geographic coordinate (lat: X, lon: Y format)",
        sub_type="LABELED_COORD",
    ),
    RegexRule(
        entity="GEO_COORDINATE",
        pattern=_DMS,
        priority=Priority.MEDIUM,
        description="DMS coordinate (48°51'24N, 2°21'08E format)",
        sub_type="DMS_COORD",
    ),
    RegexRule(
        entity="GEO_COORDINATE",
        pattern=_DECIMAL_PAIR,
        priority=Priority.MEDIUM,
        description="Decimal degree coordinate pair (lat, lon e.g. 12.9716, 77.5946)",
        validator=_geo_pair_valid,
        sub_type="DECIMAL_COORD",
        context_keywords=["coordinates", "location", "gps", "lat", "lon", "latitude", "longitude", "geo"],
    ),
]
