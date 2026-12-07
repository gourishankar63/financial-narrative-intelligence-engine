"""
regex/labels/aircraft_identifier.py
─────────────────────────────────────
Label: AIRCRAFT_IDENTIFIER
Covers: Aircraft tail numbers (N-reg US, VT India, G UK, etc.),
        ICAO airport codes (4 letters), IATA airport codes (3 letters),
        flight numbers.

ICAO and IATA are generic uppercase patterns — context keywords required.
Tail numbers often have distinctive country prefixes.

Priority: HIGH (country-prefix tail numbers), MEDIUM (generic / with context)
"""

from regex.base import Priority, RegexRule

# ─── Tail Numbers (country prefix-specific) ───────────────────────────────────

# US N-registration: N + 1–5 digits + optional 1–2 letters
_TAIL_US = r"\bN\d{1,5}[A-Z]{0,2}\b"

# India VT-registration: VT- + 3 uppercase letters
_TAIL_INDIA = r"\bVT-[A-Z]{3}\b"

# UK G-registration: G- + 4 uppercase letters
_TAIL_UK = r"\bG-[A-Z]{4}\b"

# Germany D-registration: D- + 4 uppercase letters  (D-ABCD)
_TAIL_DE = r"\bD-[A-Z]{4}\b"

# France F-registration: F- + 4 uppercase (F-ABCD) or F-WXYZ
_TAIL_FR = r"\bF-[A-Z]{4}\b"

# Australia VH-registration: VH- + 3 uppercase letters
_TAIL_AU = r"\bVH-[A-Z]{3}\b"

# Canada C-registration: C- + 4 alphanumeric
_TAIL_CA = r"\bC-[A-Z]{4}\b"

# Generic 2-letter country prefix + hyphen + 3-4 letters (covers most ICAO registrations)
_TAIL_GENERIC = r"\b[A-Z]{2}-[A-Z]{3,4}\b"

# ─── Flight Number ────────────────────────────────────────────────────────────
# 2-letter IATA airline code + 1–4 digits (e.g. AI123, EK204, AA5678)
_FLIGHT_NO = r"\b[A-Z]{2}\d{1,4}\b"

# ─── ICAO Airport Code (4 letters) ───────────────────────────────────────────
_ICAO_AIRPORT = r"\b[A-Z]{4}\b"

# ─── IATA Airport Code (3 letters) ───────────────────────────────────────────
_IATA_AIRPORT = r"\b[A-Z]{3}\b"

RULES = [
    # Country-specific tail numbers — high confidence, no context needed
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_US,
        priority=Priority.HIGH,
        description="US aircraft registration (N-number, e.g. N12345A)",
        sub_type="TAIL_US",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_INDIA,
        priority=Priority.HIGH,
        description="India aircraft registration (VT-XXX)",
        sub_type="TAIL_INDIA",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_UK,
        priority=Priority.HIGH,
        description="UK aircraft registration (G-XXXX)",
        sub_type="TAIL_UK",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_AU,
        priority=Priority.HIGH,
        description="Australia aircraft registration (VH-XXX)",
        sub_type="TAIL_AU",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_DE,
        priority=Priority.HIGH,
        description="Germany aircraft registration (D-XXXX)",
        sub_type="TAIL_DE",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_FR,
        priority=Priority.HIGH,
        description="France aircraft registration (F-XXXX)",
        sub_type="TAIL_FR",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_CA,
        priority=Priority.HIGH,
        description="Canada aircraft registration (C-XXXX)",
        sub_type="TAIL_CA",
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_TAIL_GENERIC,
        priority=Priority.MEDIUM,
        description="Generic aircraft registration (2-letter country prefix + 3-4 letters)",
        sub_type="TAIL_GENERIC",
        context_keywords=["tail", "registration", "aircraft", "airplane", "plane", "tail number"],
    ),
    # Flight number — medium confidence
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_FLIGHT_NO,
        priority=Priority.MEDIUM,
        description="Flight number — 2-letter IATA airline code + 1–4 digits (e.g. AI123)",
        sub_type="FLIGHT_NUMBER",
        context_keywords=["flight", "flt", "flight number", "departure", "arrival", "airline"],
    ),
    # Generic airport codes — must have context
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_ICAO_AIRPORT,
        priority=Priority.LOW,
        description="ICAO airport code — 4 uppercase letters (e.g. VABB, KJFK)",
        sub_type="ICAO_AIRPORT",
        context_keywords=["icao", "airport", "aerodrome", "departure airport", "arrival airport"],
    ),
    RegexRule(
        entity="AIRCRAFT_IDENTIFIER",
        pattern=_IATA_AIRPORT,
        priority=Priority.LOW,
        description="IATA airport code — 3 uppercase letters (e.g. BOM, JFK, LHR)",
        sub_type="IATA_AIRPORT",
        context_keywords=["iata", "airport code", "airport", "departure", "arrival"],
    ),
]
