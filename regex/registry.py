"""
regex/registry.py
──────────────────
Assembles ALL_RULES — the master ordered list of RegexRule objects consumed
by the FinBERT prediction pipeline.

ORDERING PRINCIPLE (conflict-first):
  Rules are ordered from most-specific / highest-priority to least-specific.
  When spans overlap, predict.py's resolve_span_conflicts() gives the higher
  priority_rank the win. Applying more-specific patterns first also ensures
  compiled patterns are attempted in the right order when iterating over
  CUSTOM_PATTERN_RULES.

To add a new label:
  1. Create  regex/labels/<label>.py  with a  RULES: List[RegexRule]
  2. Import it here and append to ORDERED_LABEL_MODULES
  3. Run tests:  python -m pytest regex/tests/ -v
"""

from __future__ import annotations

from typing import List

from regex.base import RegexRule

# ─── Label module imports ─────────────────────────────────────────────────────
# Import order mirrors the conflict-resolution priority order described in
# the implementation plan.
# ── Context-gated institution-specific labels (added phase 2) ────────────────
# from regex.labels import payment_instruction
from regex.labels import (
    account_identifier,
    aircraft_identifier,
    audit_identifier,
    bank_identifier,
    branch_identifier,
    card_identifier,
    company_identifier,
    container_identifier,
    contract_identifier,
    crypto_address,
    crypto_identifier,
    crypto_transaction,
    date,
    datetime_,
    device_identifier,
    digital_identifier,
    document_identifier,
    domain,
    email,
    employee_identifier,
    file_identifier,
    geo_coordinate,
    government_identifier,
    hs_code,
    insurance_identifier,
    ip_address,
    legal_identifier,
    loan_identifier,
    mac_address,
    merchant_identifier,
    money,
    network_identifier,
    payment_identifier,
    percentage,
    phone_number,
    quantity,
    security_identifier,
    terminal_identifier,
    time_,
    url,
    vehicle_identifier,
    vessel_identifier,
    workflow_identifier,
)

# ─── Ordered module list ──────────────────────────────────────────────────────
# Each entry is a module that exposes a  RULES: List[RegexRule]  attribute.
# Rules from earlier modules take precedence via priority + span-overlap resolution.

ORDERED_LABEL_MODULES = [
    # 1. DATETIME — must consume full timestamps before DATE or TIME fire
    datetime_,
    # 2. DATE — after DATETIME
    date,
    # 3. TIME — after DATETIME
    time_,
    # 4. URL — consumes full URL before DOMAIN grabs domain part
    url,
    # 5. EMAIL — consumes email before DOMAIN grabs domain part
    email,
    # 6. MAC_ADDRESS — before IP_ADDRESS (shares hex-colon pattern with IPv6)
    mac_address,
    # 7. IP_ADDRESS — after MAC
    ip_address,
    # 8. CRYPTO_TRANSACTION — 64-char hex (EVM 0x prefix or raw with context)
    crypto_transaction,
    # 9. CRYPTO_ADDRESS — shorter than TX hash; ETH 40-char hex
    crypto_address,
    # 10. CRYPTO_IDENTIFIER — smart contracts (same pattern as ETH addr, context-gated)
    crypto_identifier,
    # 11. FILE_IDENTIFIER — hash patterns overlap with crypto TX; context-gated
    file_identifier,
    # 12. DIGITAL_IDENTIFIER — cert fingerprints (hex with colons), PEM headers
    digital_identifier,
    # 13. CARD_IDENTIFIER — Luhn-validated card numbers before BANK_IDENTIFIER
    card_identifier,
    # 14. BANK_IDENTIFIER — IBAN, SWIFT, IFSC, etc.
    bank_identifier,
    # 15. GOVERNMENT_IDENTIFIER — Aadhaar, PAN, SSN, etc.
    government_identifier,
    # 16. COMPANY_IDENTIFIER — LEI, DUNS, CIN, etc.
    company_identifier,
    # 17. SECURITY_IDENTIFIER — ISIN, CUSIP, SEDOL, FIGI
    security_identifier,
    # 18. VESSEL_IDENTIFIER — IMO, MMSI, Call Sign
    vessel_identifier,
    # 19. AIRCRAFT_IDENTIFIER — tail numbers, flight numbers, ICAO/IATA codes
    aircraft_identifier,
    # 20. CONTAINER_IDENTIFIER — ISO 6346
    container_identifier,
    # 21. DEVICE_IDENTIFIER — IMEI, IMSI (context + validator required)
    device_identifier,
    # 22. HS_CODE — trade tariff codes
    hs_code,
    # 23. MONEY — currency + amount
    money,
    # 24. PERCENTAGE — % and per cent
    percentage,
    # 25. GEO_COORDINATE — lat/lon pairs
    geo_coordinate,
    # 26. NETWORK_IDENTIFIER — ASN, port, session (applied late — broad patterns)
    network_identifier,
    # 27. DOMAIN — leftover domain tokens after URL/EMAIL consumed
    domain,
    # 28. PHONE_NUMBER — applied last to avoid conflict with IPs/dates
    phone_number,
    # 29. QUANTITY — quantity + unit
    quantity,
    # ── Phase 2: Context-gated institution-specific labels ──────────────────
    # These rely heavily on context_keywords. Applied after all pure-regex
    # labels so they only fire on residual spans not already consumed.
    # 30. PAYMENT_IDENTIFIER — UTR, UETR/UUID, ISO 20022 IDs
    payment_identifier,
    # 31. PAYMENT_INSTRUCTION — ISO 20022 instruction fields, Mandate IDs
    # payment_instruction,
    # 32. ACCOUNT_IDENTIFIER — account numbers, CIF, virtual accounts
    account_identifier,
    # 33. DOCUMENT_IDENTIFIER — invoice, PO, cheque, LC numbers
    document_identifier,
    # 34. LOAN_IDENTIFIER — loan numbers, mortgage, credit facility
    loan_identifier,
    # 35. INSURANCE_IDENTIFIER — policy numbers, claim numbers
    insurance_identifier,
    # 36. MERCHANT_IDENTIFIER — MCC, Merchant ID, Acquirer MID
    merchant_identifier,
    # 37. TERMINAL_IDENTIFIER — ATM ID, POS terminal, Kiosk ID
    terminal_identifier,
    # 38. BRANCH_IDENTIFIER — branch codes and IDs
    branch_identifier,
    # 39. EMPLOYEE_IDENTIFIER — employee ID, staff number, user ID
    employee_identifier,
    # 40. AUDIT_IDENTIFIER — maker/checker/approval/audit IDs
    audit_identifier,
    # 41. WORKFLOW_IDENTIFIER — batch/job/queue/process IDs
    workflow_identifier,
    # 42. LEGAL_IDENTIFIER — court case, FIR, warrant numbers
    legal_identifier,
    # 43. CONTRACT_IDENTIFIER — contract/agreement numbers
    contract_identifier,
    # 44. VEHICLE_IDENTIFIER — vehicle registration, railway wagon numbers
    vehicle_identifier,
]


def _build_rules() -> List[RegexRule]:
    """
    Assemble and compile all rules in conflict-safe order.
    Pre-compiles each pattern at startup so regex matching is fast at inference time.
    """
    all_rules: List[RegexRule] = []
    for module in ORDERED_LABEL_MODULES:
        for rule in module.RULES:
            rule.compile()  # pre-compile at startup
            all_rules.append(rule)
    return all_rules


# ─── Public API ───────────────────────────────────────────────────────────────

ALL_RULES: List[RegexRule] = _build_rules()


def get_rules_for_label(label: str) -> List[RegexRule]:
    """Return all rules for a specific entity label (case-sensitive)."""
    return [r for r in ALL_RULES if r.entity == label]


def get_rules_as_dicts() -> List[dict]:
    """
    Return all rules as plain dicts compatible with predict.py's
    CUSTOM_PATTERN_RULES / extract_custom_patterns() format.
    """
    return [r.to_dict() for r in ALL_RULES]


def list_labels() -> List[str]:
    """Return all unique entity labels registered in the engine."""
    seen = []
    for r in ALL_RULES:
        if r.entity not in seen:
            seen.append(r.entity)
    return seen
