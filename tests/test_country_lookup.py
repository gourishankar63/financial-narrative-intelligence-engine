import pytest

from lookup.rust_lookup import CountryLookupEngine
from processing.normalizer import TextNormalizer


@pytest.fixture(scope="module")
def country_engine():
    return CountryLookupEngine()


def test_exact_country_matching(country_engine):
    text = "Shipment from Hamburg, Germany to Port of Singapore."
    matches = country_engine.find_countries(text)

    names = [m["canonical_name"] for m in matches]
    assert "Germany" in names
    assert "Singapore" in names

    germany = next(m for m in matches if m["canonical_name"] == "Germany")
    assert germany["value"] == "Germany"
    assert germany["country_code"] == "DEU"
    assert germany["alpha_2"] == "DE"


def test_word_boundary_safety(country_engine):
    # 'Oman' should NOT match inside 'Woman'
    text = "The woman requested a wire transfer from the bank."
    matches = country_engine.find_countries(text)
    assert len(matches) == 0, f"False positive detected: {matches}"


def test_native_and_translation_names(country_engine):
    # German native name 'Deutschland'
    text = "Lieferung nach Deutschland erfolgt per Schiff."
    matches = country_engine.find_countries(text)
    assert len(matches) == 1
    assert matches[0]["canonical_name"] == "Germany"
    assert matches[0]["value"] == "Deutschland"

    # French translation 'États-Unis'
    text2 = "Exportation vers les États-Unis d'Amérique."
    matches2 = country_engine.find_countries(text2)
    assert any("United States" in m["canonical_name"] for m in matches2)


def test_historic_country_matching(country_engine):
    text = "Supply contract negotiated under the former USSR trade accord."
    matches = country_engine.find_countries(text)
    assert len(matches) == 1
    assert matches[0]["canonical_name"] == "USSR"
    assert matches[0]["is_historic"] is True


def test_context_gated_alpha2_codes(country_engine):
    # 1. Bare 'in' and 'us' in normal text should NOT match India / US
    normal_text = "We are in the branch with us."
    assert len(country_engine.find_countries(normal_text)) == 0

    # 2. Context-gated code 'ORIGIN: SY' should match Syria
    context_text = "MT700 45A: GOODS CRUDE OIL / ORIGIN: SY / LOAD PORT TARTOUS"
    matches = country_engine.find_countries(context_text)
    assert len(matches) == 1
    assert matches[0]["canonical_name"] == "Syria"
    assert matches[0]["value"] == "SY"


def test_case_sensitive_alpha3_collision_safety(country_engine):
    # Lowercase 'are' (common verb) should NOT match United Arab Emirates
    text = "The items are ready for loading."
    matches = country_engine.find_countries(text)
    assert len(matches) == 0, f"False positive on verb 'are': {matches}"


def test_fuzzy_matching_on_typos(country_engine):
    # Typo 'Singapre' -> Singapore
    text = "Vessel arrival at Singapre port terminal."
    matches = country_engine.find_countries(text)
    assert len(matches) == 1
    assert matches[0]["canonical_name"] == "Singapore"
    assert matches[0]["value"] == "Singapre"
    assert matches[0]["match_type"] == "Fuzzy"


def test_normalizer_offset_integration(country_engine):
    raw_text = "REMITTANCE /// FOR SHIPMENT TO ‘GERMANY’ AND “SOUTH KOREA” ##"
    norm_text, norm_to_orig, normalizer = TextNormalizer.normalize(raw_text)

    matches = country_engine.find_countries(norm_text)
    assert len(matches) == 2

    for m in matches:
        orig_start, orig_end = normalizer.map_span(m["start"], m["end"])
        orig_slice = raw_text[orig_start:orig_end]
        assert m["value"].lower() in orig_slice.lower()
