from processing.normalizer import TextNormalizer


def test_unicode_dash_and_quote_normalization():
    # En-dash, Em-dash, curly quotes, backticks
    raw_text = "INV–12345 ‘PAYMENT’ FOR “GOODS” — REF`99"
    norm_text, norm_to_orig, normalizer = TextNormalizer.normalize(raw_text)

    assert norm_text == "INV-12345 'PAYMENT' FOR \"GOODS\" - REF'99"

    # Verify offset mapping for 'PAYMENT'
    norm_start = norm_text.find("PAYMENT")
    norm_end = norm_start + len("PAYMENT")
    orig_slice = normalizer.extract_original_span(norm_start, norm_end)
    assert orig_slice == "PAYMENT"


def test_repeated_special_characters_noise_reduction():
    # ##, ---, ///, &&, ::, excessive spaces
    raw_text = "##  INV---12345  ///  PO&&99  ::  REF  "
    norm_text, norm_to_orig, normalizer = TextNormalizer.normalize(raw_text)

    assert norm_text == "# INV-12345 / PO&99 : REF"

    # Check span for "INV-12345"
    norm_start = norm_text.find("INV-12345")
    norm_end = norm_start + len("INV-12345")
    orig_slice = normalizer.extract_original_span(norm_start, norm_end)
    assert orig_slice == "INV---12345"


def test_iso20022_slash_tags_preservation():
    # ISO 20022 remittance unstructured format
    raw_text = "///INV/12345///PO/9988///ROC/7766///"
    norm_text, norm_to_orig, normalizer = TextNormalizer.normalize(raw_text)

    assert norm_text == "/INV/12345/PO/9988/ROC/7766/"

    # Check span for "/INV/12345/"
    norm_start = norm_text.find("/INV/12345/")
    norm_end = norm_start + len("/INV/12345/")
    orig_slice = normalizer.extract_original_span(norm_start, norm_end)
    assert orig_slice == "///INV/12345///"


def test_meaningful_banking_characters_preserved():
    # Preserve -, /, ., &, #, %, :, _
    raw_text = "PO#12345 ACME & CO. RATE 5.5% ACCT: 9876_01"
    norm_text, norm_to_orig, normalizer = TextNormalizer.normalize(raw_text)

    assert norm_text == "PO#12345 ACME & CO. RATE 5.5% ACCT: 9876_01"

    # Span check for PO#12345
    norm_start = norm_text.find("PO#12345")
    norm_end = norm_start + len("PO#12345")
    orig_slice = normalizer.extract_original_span(norm_start, norm_end)
    assert orig_slice == "PO#12345"


def test_empty_and_whitespace_only_strings():
    assert TextNormalizer.normalize("")[0] == ""
    assert TextNormalizer.normalize("   ")[0] == ""
    assert TextNormalizer.normalize(None)[0] == ""
