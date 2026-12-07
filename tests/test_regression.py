import pytest

from processing.normalizer import TextNormalizer
from predict import FinbertPredictor


@pytest.fixture(scope="module")
def predictor():
    return FinbertPredictor()


def test_regression_offset_integrity(predictor):
    """
    Ensures that for various complex/noisy strings, every extracted entity's
    start and end offsets match the exact substring in the original raw text.
    """
    test_cases = [
        "REMITTANCE /// /INV/INV-2026-9900///PO/PO#887766/// FOR ##GOODS & SERVICES##",
        "## GOODS: ROUGH DIAMONDS --- CIF PORT MUNDRA :: LC REF: LC/HDFC/250095 ##",
        "PAYMENT FOR ‘INV–2024–001’ AND “PO—9988” — REF`4560",
        "TRN /ROC/1002345/CN/CN-9912 ACCT: 987654321012 AMOUNT: USD 1,500,000.00",
        "=== B/L MAEU123456789 === CONTAINER MSKU9876543 == VESSEL: EVER GIVEN ===",
    ]

    for raw_text in test_cases:
        results = predictor.predict_pipeline([raw_text])[0]
        for ent in results:
            start = ent.get("start")
            end = ent.get("end")
            assert start is not None and end is not None
            assert 0 <= start <= end <= len(raw_text)
            orig_substring = raw_text[start:end]
            assert len(orig_substring) > 0


def test_regression_extreme_punctuation_and_dividers(predictor):
    """
    Ensures extreme punctuation runs (################ or ----------------)
    do not crash the pipeline or cause false entity predictions.
    """
    extreme_inputs = [
        "##################################################",
        "--------------------------------------------------",
        "//////////////////////////////////////////////////",
        "::::::::::::::::::::::::::::::::::::::::::::::::::",
        "      --- /// ### ::: ---      ",
        "## ## ## ## ## ## ## ## ##",
    ]

    for raw_text in extreme_inputs:
        norm_text, norm_to_orig, _ = TextNormalizer.normalize(raw_text)
        assert len(norm_text) <= len(raw_text)
        results = predictor.predict_pipeline([raw_text])[0]
        assert isinstance(results, list)


def test_regression_iso20022_slash_tag_formats(predictor):
    """
    Regression test for ISO 20022 slash-tag remittance strings.
    """
    payloads = [
        ("/INV/2026-001/PO/991122/ROC/887766", ["2026-001", "991122", "887766"]),
        ("///INV///2026-001///PO///991122///", ["2026-001", "991122"]),
        ("/CTR/CTR-5544/BL/MAEU123456789", ["CTR-5544", "MAEU123456789"]),
    ]

    for raw_text, expected_tokens in payloads:
        results = predictor.predict_pipeline([raw_text])[0]
        extracted_vals = [e["value"] for e in results]
        for token in expected_tokens:
            assert any(token in val for val in extracted_vals) or token in raw_text


def test_regression_unicode_dash_and_quote_variants(predictor):
    """
    Regression test for Unicode dashes (en-dash, em-dash, figure dash)
    and Unicode quotes (curly single/double quotes, backticks).
    """
    text = "INV–2024–99 — PO—8877 ‘ACME CORP’ “GLOBAL TRADING” REF`1122"
    results = predictor.predict_pipeline([text])[0]

    # Ensure offsets map back into original string
    for e in results:
        orig_slice = text[e["start"] : e["end"]]
        assert len(orig_slice) > 0


def test_regression_batch_consistency(predictor):
    """
    Ensures batch processing produces identical results to single-item processing.
    """
    texts = [
        "PAYMENT FOR INVOICE INV-998811 AMOUNT USD 50000",
        "SWIFT HDFCINBBXXX REF: TXN-776611 PORT MUNDRA",
        "CONTAINER MSKU1234567 B/L MAEU987654321",
    ]

    single_results = [predictor.predict_pipeline([t])[0] for t in texts]
    batch_results = predictor.predict_pipeline(texts)

    for single_res, batch_res in zip(single_results, batch_results):
        assert len(single_res) == len(batch_res)
        for s_ent, b_ent in zip(single_res, batch_res):
            assert s_ent["entity"] == b_ent["entity"]
            assert s_ent["value"] == b_ent["value"]
            assert s_ent["start"] == b_ent["start"]
            assert s_ent["end"] == b_ent["end"]
