"""
Unit test for regex sub_type propagation in FinBERT prediction pipeline.
Asserts that extracted entities carry the exact sub_type defined on the rule.
"""

import pytest

from predict import FinbertPredictor
from regex import CUSTOM_PATTERN_RULES


@pytest.fixture(scope="module")
def predictor():
    """Module-scoped predictor to load weights once."""
    return FinbertPredictor()


def test_rules_have_sub_types():
    """Verify that CUSTOM_PATTERN_RULES dictionaries retain the sub_type attribute."""
    rules_with_sub_type = [r for r in CUSTOM_PATTERN_RULES if r.get("sub_type")]
    assert len(rules_with_sub_type) > 0, "No rules found with sub_type"

    pan_rules = [r for r in CUSTOM_PATTERN_RULES if r.get("sub_type") == "PAN_INDIA"]
    assert len(pan_rules) == 1, "PAN_INDIA rule not found"
    assert pan_rules[0]["entity"] == "GOVERNMENT_IDENTIFIER"


def test_subtype_propagation_in_custom_entities(predictor):
    """Verify extract_custom_patterns attaches sub_type to extracted spans."""
    text = "PAN: ABCDE1234F, IFSC: HDFC0001234, IMO 9234567, CIN: U72939MH2008PLC837111"

    custom_preds = predictor.extract_custom_patterns(text)
    subtypes = {p.get("sub_type"): p for p in custom_preds if p.get("sub_type")}

    assert "PAN_INDIA" in subtypes
    assert subtypes["PAN_INDIA"]["word"] == "ABCDE1234F"
    assert subtypes["PAN_INDIA"]["entity"] == "GOVERNMENT_IDENTIFIER"

    assert "IFSC" in subtypes
    assert subtypes["IFSC"]["word"] == "HDFC0001234"
    assert subtypes["IFSC"]["entity"] == "BANK_IDENTIFIER"

    assert "IMO_NUMBER" in subtypes
    assert subtypes["IMO_NUMBER"]["word"] == "IMO 9234567"
    assert subtypes["IMO_NUMBER"]["entity"] == "VESSEL_IDENTIFIER"

    assert "CIN_INDIA" in subtypes
    assert subtypes["CIN_INDIA"]["word"] == "U72939MH2008PLC837111"
    assert subtypes["CIN_INDIA"]["entity"] == "COMPANY_IDENTIFIER"


def test_subtype_propagation_in_pipeline_output(predictor):
    """Verify postprocess preserves sub_type in the final entity dictionary."""
    text = "Payment to ACME Corp PAN: ABCDE1234F IFSC: HDFC0001234"

    results = predictor.predict_pipeline([text])[0]
    subtypes = {e.get("sub_type"): e for e in results if e.get("sub_type")}

    assert "PAN_INDIA" in subtypes, "PAN_INDIA sub_type missing from pipeline output"
    assert subtypes["PAN_INDIA"]["value"] == "ABCDE1234F"
    assert subtypes["PAN_INDIA"]["entity"] == "GOVERNMENT_IDENTIFIER"

    assert "IFSC" in subtypes, "IFSC sub_type missing from pipeline output"
    assert subtypes["IFSC"]["value"] == "HDFC0001234"
    assert subtypes["IFSC"]["entity"] == "BANK_IDENTIFIER"
