import re


def test_pattern():
    pattern = r"(?i)(?:\bQTY[:\-\s]*)?(?<![A-Za-z0-9\-\.])(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)\s+(NOS|NO|PCS|PC|PIECES|UNIT|UNITS|KG|KGS|MT|TON|TONS|LTR|LTRS|L|SET|SETS|BOX|BOXES|CARTON|CARTONS|BAG|BAGS)(?:\.|\b)(?:\s+OF\b)?"

    positives = [
        "22 NOS",
        "22 NOS.",
        "436 PCS",
        "500 PCS OF STEEL COILS",
        "1,250 KG",
        "2.5 MT",
        "QTY: 100 PCS",
        "QTY-50 NOS",
        "10 CARTONS",
        "5 BOXES",
        "SUPPLY OF 22 NOS. TOSHIBA BRAND ELEVATORS",
    ]

    negatives = [
        "DTD 04-04-2026",
        "PI-31003",
        "INV-4587",
        "USD 50,000",
        "VT-ABC",
        "IMO 1234567",
        "HDFCINBBXXX",
        "23.MAY.2016",
    ]

    print("POSITIVES:")
    for p in positives:
        matches = re.finditer(pattern, p)
        for m in matches:
            print(f"'{p}' -> '{m.group(0)}' (qty: '{m.group(1)}', unit: '{m.group(2)}')")

    print("\nNEGATIVES:")
    for n in negatives:
        matches = re.finditer(pattern, n)
        for m in matches:
            print(f"FAILED NEGATIVE: '{n}' -> '{m.group(0)}'")


test_pattern()
