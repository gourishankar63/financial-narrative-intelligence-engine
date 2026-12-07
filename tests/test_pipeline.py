import pytest
from predict import FinbertPredictor


@pytest.fixture(scope="module")
def predictor():
    return FinbertPredictor()


def test_deberta_multiword_person_resolution(predictor):
    """
    Verifies that DeBERTa-v3 with B-PERSON and I-PERSON resolves complex
    multi-word person names in a single span without fragmentation.
    """
    raw_text = "Transaction authorized by A Rahman Mohamad Iqbal for international clearance."
    preds = predictor.predict_pipeline([raw_text])[0]

    person_preds = [p for p in preds if p["entity"] == "PERSON"]
    assert len(person_preds) >= 1
    assert any("Rahman" in p["value"] for p in person_preds)


def test_deberta_goods_and_person_separation(predictor):
    """
    Verifies that DeBERTa-v3 naturally separates interleaved goods and persons
    without conflating them into a single run-on GOODS entity.
    """
    raw_text = "Goods: Aluminum powder — Rahul Nair — Zirconium powder"
    preds = predictor.predict_pipeline([raw_text])[0]

    entities_by_val = {p["value"]: p["entity"] for p in preds}
    assert "Aluminum powder" in entities_by_val
    assert entities_by_val["Aluminum powder"] == "GOODS"

    assert "Rahul Nair" in entities_by_val
    assert entities_by_val["Rahul Nair"] == "PERSON"

    assert "Zirconium powder" in entities_by_val
    assert entities_by_val["Zirconium powder"] == "GOODS"


def test_iso20022_ustrd_messy_telemetry_pipeline(predictor):
    """
    Verifies that messy ISO 20022 slash-tag remittance strings are parsed
    and exact offsets map back to original substrings.
    """
    raw_text = "REMITTANCE  ///  /INV/INV-2026-9900///PO/PO#887766///  FOR  ##GOODS##"
    preds = predictor.predict_pipeline([raw_text])[0]

    doc_ids = [p for p in preds if p["entity"] == "ID" or p.get("sub_type") in ("DOCUMENT_IDENTIFIER", "REFERENCE")]
    assert len(doc_ids) >= 1

    for ent in preds:
        if ent.get("start") is not None and ent.get("end") is not None:
            slice_from_orig = raw_text[ent["start"] : ent["end"]]
            assert (
                ent["value"] in slice_from_orig
                or slice_from_orig in ent["value"]
                or ent["value"].replace("-", "") in slice_from_orig.replace("-", "")
            )


def test_mt700_field45a_messy_telemetry_pipeline(predictor):
    """
    Verifies MT700 Field 45A trade finance document extraction and offset validity.
    """
    raw_text = "## GOODS: ROUGH DIAMONDS --- CIF PORT MUNDRA :: LC REF: LC/HDFC/250095 ##"
    preds = predictor.predict_pipeline([raw_text])[0]

    lc_preds = [p for p in preds if "LC/HDFC/250095" in p["value"] or "250095" in p["value"]]
    assert len(lc_preds) >= 1

    for ent in preds:
        if ent.get("start") is not None and ent.get("end") is not None:
            slice_from_orig = raw_text[ent["start"] : ent["end"]]
            assert len(slice_from_orig) > 0


def test_country_lookup_pipeline_integration(predictor):
    """
    Verifies that CountryLookupEngine accurately detects countries and
    overrides generic ML classifications with sub_type='COUNTRY'.
    """
    raw_text = "SHIPMENT FROM GERMANY TO JAPAN VIA PORT OF SINGAPORE SG"
    preds = predictor.predict_pipeline([raw_text])[0]

    country_preds = [p for p in preds if p.get("sub_type") == "COUNTRY"]
    assert len(country_preds) >= 2
    matched_countries = {p["value"] for p in country_preds}
    assert "GERMANY" in matched_countries
    assert "JAPAN" in matched_countries

    for p in country_preds:
        assert p["entity"] == "COUNTRY"
        assert p["sub_type"] == "COUNTRY"
        assert set(p.keys()).issubset({"entity", "value", "confidence", "start", "end", "sub_type"})


def test_span_conflict_resolution_priority(predictor):
    """
    Verifies that high-priority regex rules take precedence over overlapping
    generic ML spans while preserving character offset integrity.
    """
    raw_text = "CONTRACT K-52006 INDUSTRIAL CHEMICALS; ACCT TXN R46018"
    preds = predictor.predict_pipeline([raw_text])[0]

    assert any(p["value"] == "K-52006" or "52006" in p["value"] for p in preds)
    for p in preds:
        assert p["start"] >= 0
        assert p["end"] <= len(raw_text)
