"""
tests/test_label_mapper.py
──────────────────────────
Unit tests for the centralized output label mapper in processing/mapper.py.
Verifies all model and regex entity transformations and sub_type preservation.
"""

from processing.mapper import OUTPUT_LABEL_MAP, map_entities, map_entity_label


def test_model_label_mapping():
    assert map_entity_label("PERSON") == "PERSON"
    assert map_entity_label("ORG") == "ORG"
    assert map_entity_label("VESSEL") == "VESSEL"
    assert map_entity_label("AIRCRAFT") == "AIRCRAFT"
    assert map_entity_label("GOODS") == "GOODS"
    assert map_entity_label("ADDRESS") == "ADDRESS"
    assert map_entity_label("REFERENCE") == "ID"
    assert map_entity_label("AMOUNT") == "ID"
    assert map_entity_label("ACCOUNT") == "ID"
    assert map_entity_label("SWIFT") == "ID"
    assert map_entity_label("DATE") == "DATE"
    assert map_entity_label("TIME") == "TIME"
    assert map_entity_label("EMAIL") == "EMAIL"
    assert map_entity_label("PHONE") == "PHONE"


def test_regex_identifier_mapping():
    assert map_entity_label("BANK_IDENTIFIER") == "ID"
    assert map_entity_label("DOCUMENT_IDENTIFIER") == "ID"
    assert map_entity_label("PAYMENT_IDENTIFIER") == "ID"
    assert map_entity_label("CARD_IDENTIFIER") == "ID"
    assert map_entity_label("GOVERNMENT_IDENTIFIER") == "ID"
    assert map_entity_label("COMPANY_IDENTIFIER") == "ID"
    assert map_entity_label("SECURITY_IDENTIFIER") == "ID"
    assert map_entity_label("CONTAINER_IDENTIFIER") == "ID"
    assert map_entity_label("VESSEL_IDENTIFIER") == "ID"
    assert map_entity_label("AIRCRAFT_IDENTIFIER") == "ID"
    assert map_entity_label("VEHICLE_IDENTIFIER") == "ID"
    assert map_entity_label("CONTRACT_IDENTIFIER") == "ID"
    assert map_entity_label("LOAN_IDENTIFIER") == "ID"
    assert map_entity_label("INSURANCE_IDENTIFIER") == "ID"
    assert map_entity_label("DEVICE_IDENTIFIER") == "ID"
    assert map_entity_label("HS_CODE") == "ID"


def test_crypto_and_digital_mapping():
    assert map_entity_label("CRYPTO_ADDRESS") == "ID"
    assert map_entity_label("CRYPTO_TRANSACTION") == "ID"
    assert map_entity_label("CRYPTO_IDENTIFIER") == "ID"
    assert map_entity_label("NETWORK_IDENTIFIER") == "ID"
    assert map_entity_label("DIGITAL_IDENTIFIER") == "ID"
    assert map_entity_label("FILE_IDENTIFIER") == "ID"


def test_financial_and_country_mapping():
    assert map_entity_label("MONEY") == "AMOUNT"
    assert map_entity_label("QUANTITY") == "QUANTITY"
    assert map_entity_label("PERCENTAGE") == "PERCENTAGE"
    assert map_entity_label("COUNTRY") == "COUNTRY"
    assert map_entity_label("GEO_COORDINATE") == "ADDRESS"
    assert map_entity_label("DATETIME") == "DATE"
    assert map_entity_label("PHONE_NUMBER") == "PHONE"


def test_technical_and_network_labels_preserved():
    assert map_entity_label("URL") == "URL"
    assert map_entity_label("DOMAIN") == "DOMAIN"
    assert map_entity_label("IP_ADDRESS") == "IP_ADDRESS"
    assert map_entity_label("MAC_ADDRESS") == "MAC_ADDRESS"


def test_map_entities_in_place_and_preserves_subtype():
    entities = [
        {"entity": "PERSON", "value": "Rahul Sharma", "confidence": 0.99},
        {"entity": "BANK_IDENTIFIER", "value": "HDFCINBBXXX", "sub_type": "SWIFT_BIC"},
        {"entity": "GOVERNMENT_IDENTIFIER", "value": "ABCDE1234F", "sub_type": "PAN_INDIA"},
        {"entity": "DOCUMENT_IDENTIFIER", "value": "INV-2026-001", "sub_type": "COMMERCIAL_INVOICE"},
        {"entity": "COUNTRY", "value": "North Korea", "sub_type": "COUNTRY"},
        {"entity": "MONEY", "value": "USD 50,000.00", "sub_type": "CODE_AMOUNT"},
    ]

    mapped = map_entities(entities)

    assert mapped[0]["entity"] == "PERSON"
    assert mapped[0]["value"] == "Rahul Sharma"

    assert mapped[1]["entity"] == "ID"
    assert mapped[1]["sub_type"] == "SWIFT_BIC"

    assert mapped[2]["entity"] == "ID"
    assert mapped[2]["sub_type"] == "PAN_INDIA"

    assert mapped[3]["entity"] == "ID"
    assert mapped[3]["sub_type"] == "COMMERCIAL_INVOICE"

    assert mapped[4]["entity"] == "COUNTRY"
    assert mapped[4]["sub_type"] == "COUNTRY"

    assert mapped[5]["entity"] == "AMOUNT"
    assert mapped[5]["sub_type"] == "CODE_AMOUNT"

