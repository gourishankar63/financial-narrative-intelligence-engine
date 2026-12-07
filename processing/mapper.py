"""
labels/mapper.py
────────────────
Centralized entity label mapping for FinBERT.
Consolidates neural model and deterministic regex entities into standardized output labels.
"""

from typing import Any, Dict, List

OUTPUT_LABEL_MAP: Dict[str, str] = {
    # ── 1. NAMES ────────────────────────────────────────────────────────
    "PERSON": "NAME",
    # "ORG": "NAME",
    "ORGANIZATION": "ORG",
    # "VESSEL": "NAME",
    # "AIRCRAFT": "NAME",

    # ── 2. IDENTIFIERS (Preserve sub_type on all) ───────────────────────
    # Model References & Identifiers
    "REFERENCE": "ID",
    "AMOUNT": "ID",  # Raw numeric model predictions
    "ACCOUNT": "ID",
    "SWIFT": "ID",
    # Regex Banking & Transactions
    "BANK_IDENTIFIER": "ID",
    "ACCOUNT_IDENTIFIER": "ID",
    "DOCUMENT_IDENTIFIER": "ID",
    "PAYMENT_IDENTIFIER": "ID",
    "CARD_IDENTIFIER": "ID",
    # Regex Legal & Institutional
    "GOVERNMENT_IDENTIFIER": "ID",
    "COMPANY_IDENTIFIER": "ID",
    "SECURITY_IDENTIFIER": "ID",
    "CONTRACT_IDENTIFIER": "ID",
    "LOAN_IDENTIFIER": "ID",
    "INSURANCE_IDENTIFIER": "ID",
    "LEGAL_IDENTIFIER": "ID",
    # Regex Transport & Hardware
    "CONTAINER_IDENTIFIER": "ID",
    "VESSEL_IDENTIFIER": "ID",
    "AIRCRAFT_IDENTIFIER": "ID",
    "VEHICLE_IDENTIFIER": "ID",
    "DEVICE_IDENTIFIER": "ID",
    "HS_CODE": "ID",
    # Regex Operational & Audit
    "MERCHANT_IDENTIFIER": "ID",
    "TERMINAL_IDENTIFIER": "ID",
    "BRANCH_IDENTIFIER": "ID",
    "EMPLOYEE_IDENTIFIER": "ID",
    "AUDIT_IDENTIFIER": "ID",
    "WORKFLOW_IDENTIFIER": "ID",
    # Crypto & Digital Identifiers
    "CRYPTO_ADDRESS": "ID",
    "CRYPTO_TRANSACTION": "ID",
    "CRYPTO_IDENTIFIER": "ID",
    "NETWORK_IDENTIFIER": "ID",
    "DIGITAL_IDENTIFIER": "ID",
    "FILE_IDENTIFIER": "ID",

    # ── 3. GOODS ────────────────────────────────────────────────────────
    "GOODS": "GOODS",
    "COMMODITY": "GOODS",

    # ── 4. GEOGRAPHIC & LOCATION ────────────────────────────────────────
    "ADDRESS": "ADDRESS",
    "GEO_COORDINATE": "ADDRESS",
    "COUNTRY": "COUNTRY",

    # ── 5. DATES & TIMES ────────────────────────────────────────────────
    "DATE": "DATE",
    "DATETIME": "DATE",
    "TIME": "TIME",

    # ── 6. CONTACT ──────────────────────────────────────────────────────
    "PHONE": "PHONE",
    "PHONE_NUMBER": "PHONE",
    "EMAIL": "EMAIL",

    # ── 7. TECHNICAL & NETWORK ──────────────────────────────────────────
    "URL": "URL",
    "DOMAIN": "DOMAIN",
    "IP_ADDRESS": "IP_ADDRESS",
    "MAC_ADDRESS": "MAC_ADDRESS",

    # ── 8. FINANCIAL & QUANTITATIVE ─────────────────────────────────────
    "MONEY": "AMOUNT",  # Currency amount (e.g. USD 50,000.00)
    "QUANTITY": "QUANTITY",
    "PERCENTAGE": "PERCENTAGE",
}


def map_entity_label(label: str) -> str:
    """Return the mapped label for a given raw entity label."""
    return OUTPUT_LABEL_MAP.get(label, label)


def map_entities(entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Apply label mapping in-place to an entity dictionary list."""
    if not entities:
        return []
    for ent in entities:
        orig = ent.get("entity", "")
        ent["entity"] = OUTPUT_LABEL_MAP.get(orig, orig)
    return entities

