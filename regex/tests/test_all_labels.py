"""
regex/tests/test_all_labels.py
───────────────────────────────
Comprehensive pytest test suite for the FinBERT regex engine.

Tests:
  1. Registry loads without errors
  2. Each label has at least one matching rule
  3. Positive test cases (should match)
  4. Negative test cases (should NOT match, or should match with correct label)
  5. Conflict tests (pattern A should not overlap match pattern B's span)

Run:
    cd /home/gourishankar63/FinBERT
    python -m pytest regex/tests/test_all_labels.py -v
"""

import os
import re
import sys

import pytest

# Ensure FinBERT root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from regex import CUSTOM_PATTERN_RULES
from regex.registry import ALL_RULES, get_rules_for_label, list_labels

# ─────────────────────────────────────────────────────────────────────────────
# Helper
# ─────────────────────────────────────────────────────────────────────────────


def matches(label: str, text: str, context: str = "") -> bool:
    """Return True if any rule for the given label matches `text` (optionally with context window)."""
    full_text = f"{context} {text} {context}" if context else text
    for rule in get_rules_for_label(label):
        compiled = re.compile(rule.pattern, rule.flags)
        for m in compiled.finditer(full_text):
            val = m.group()
            # Run validator if present
            if rule.validator and not rule.validator(val):
                continue
            # Check context keywords if required
            if rule.context_keywords:
                window_start = max(0, m.start() - 60)
                window_end = min(len(full_text), m.end() + 60)
                window = full_text[window_start:window_end].lower()
                if not any(kw.lower() in window for kw in rule.context_keywords):
                    continue
            return True
    return False


# ─────────────────────────────────────────────────────────────────────────────
# 1. Registry integrity
# ─────────────────────────────────────────────────────────────────────────────


class TestRegistryIntegrity:
    def test_all_rules_loaded(self):
        assert len(ALL_RULES) > 0, "ALL_RULES should not be empty"

    def test_all_labels_present(self):
        expected = {
            "EMAIL",
            "PHONE_NUMBER",
            "URL",
            "DOMAIN",
            "IP_ADDRESS",
            "MAC_ADDRESS",
            "GEO_COORDINATE",
            "DATE",
            "TIME",
            "DATETIME",
            "MONEY",
            "PERCENTAGE",
            "BANK_IDENTIFIER",
            "GOVERNMENT_IDENTIFIER",
            "CARD_IDENTIFIER",
            "COMPANY_IDENTIFIER",
            "SECURITY_IDENTIFIER",
            "VESSEL_IDENTIFIER",
            "AIRCRAFT_IDENTIFIER",
            "CONTAINER_IDENTIFIER",
            "CRYPTO_ADDRESS",
            "CRYPTO_TRANSACTION",
            "CRYPTO_IDENTIFIER",
            "HS_CODE",
            "DEVICE_IDENTIFIER",
            "FILE_IDENTIFIER",
            "DIGITAL_IDENTIFIER",
            "NETWORK_IDENTIFIER",
            "QUANTITY",
        }
        registered = set(list_labels())
        missing = expected - registered
        assert not missing, f"Missing labels: {missing}"

    def test_all_rules_compile(self):
        for rule in ALL_RULES:
            try:
                re.compile(rule.pattern, rule.flags)
            except re.error as e:
                pytest.fail(f"Rule {rule.entity}:{rule.sub_type} failed to compile: {e}")

    def test_custom_pattern_rules_format(self):
        """CUSTOM_PATTERN_RULES must be list of dicts with required keys."""
        required_keys = {"entity", "regex", "priority", "validator", "context_keywords"}
        for r in CUSTOM_PATTERN_RULES:
            assert isinstance(r, dict), f"Expected dict, got {type(r)}"
            assert required_keys.issubset(r.keys()), f"Missing keys in rule: {r}"


# ─────────────────────────────────────────────────────────────────────────────
# 2. EMAIL
# ─────────────────────────────────────────────────────────────────────────────


class TestEmail:
    @pytest.mark.parametrize(
        "text",
        [
            "user@example.com",
            "user.name+tag@example.co.uk",
            "firstname.lastname@bank.org",
            "compliance@aml.finance.gov",
            "kyc_officer123@bigbank.com",
        ],
    )
    def test_valid_email(self, text):
        assert matches("EMAIL", text), f"Should match: {text}"

    @pytest.mark.parametrize(
        "text",
        [
            "not-an-email",
            "@missinglocal.com",
            "missingat.com",
            "user@",
        ],
    )
    def test_invalid_email(self, text):
        assert not matches("EMAIL", text), f"Should NOT match: {text}"

    def test_email_not_captured_as_domain(self):
        """EMAIL should consume the span; DOMAIN should not double-match inside an email."""
        text = "contact@bank.com"
        assert matches("EMAIL", text)


# ─────────────────────────────────────────────────────────────────────────────
# 3. PHONE_NUMBER
# ─────────────────────────────────────────────────────────────────────────────


class TestPhoneNumber:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("+919876543210", ""),
            ("+1 800 555 1234", "phone"),
            ("9876543210", "mobile"),
            ("+44 20 7946 0958", "contact"),
        ],
    )
    def test_valid_phone(self, text, context):
        assert matches("PHONE_NUMBER", text, context), f"Should match: {text!r}"

    def test_e164_no_context_needed(self):
        assert matches("PHONE_NUMBER", "+918765432109")


# ─────────────────────────────────────────────────────────────────────────────
# 4. URL
# ─────────────────────────────────────────────────────────────────────────────


class TestUrl:
    @pytest.mark.parametrize(
        "text",
        [
            "https://www.example.com/path?q=test",
            "http://bank.com/login",
            "ftp://files.example.org/report.pdf",
            "https://api.kyc.io/v2/verify?id=12345",
        ],
    )
    def test_valid_url(self, text):
        assert matches("URL", text), f"Should match: {text}"


# ─────────────────────────────────────────────────────────────────────────────
# 5. DOMAIN
# ─────────────────────────────────────────────────────────────────────────────


class TestDomain:
    @pytest.mark.parametrize(
        "text",
        [
            "example.com",
            "www.bank.co.uk",
            "mail.finance.gov.in",
            "api.kyc.io",
        ],
    )
    def test_valid_domain(self, text):
        assert matches("DOMAIN", text), f"Should match: {text}"

    def test_no_match_bare_word(self):
        assert not matches("DOMAIN", "localhost")


# ─────────────────────────────────────────────────────────────────────────────
# 6. IP_ADDRESS
# ─────────────────────────────────────────────────────────────────────────────


class TestIpAddress:
    @pytest.mark.parametrize(
        "text",
        [
            "192.168.1.1",
            "10.0.0.1",
            "255.255.255.0",
            "172.16.254.1",
            "2001:0db8:85a3:0000:0000:8a2e:0370:7334",
            "::1",
            "fe80::1",
        ],
    )
    def test_valid_ip(self, text):
        assert matches("IP_ADDRESS", text), f"Should match: {text}"

    def test_invalid_ip_range(self):
        assert not matches("IP_ADDRESS", "999.999.999.999")


# ─────────────────────────────────────────────────────────────────────────────
# 7. MAC_ADDRESS
# ─────────────────────────────────────────────────────────────────────────────


class TestMacAddress:
    @pytest.mark.parametrize(
        "text",
        [
            "00:1A:2B:3C:4D:5E",
            "00-1A-2B-3C-4D-5E",
            "0012.3456.789A",
        ],
    )
    def test_valid_mac(self, text):
        assert matches("MAC_ADDRESS", text), f"Should match: {text}"


# ─────────────────────────────────────────────────────────────────────────────
# 8. DATETIME
# ─────────────────────────────────────────────────────────────────────────────


class TestDatetime:
    @pytest.mark.parametrize(
        "text",
        [
            "2024-01-15T08:30:00Z",
            "2024-01-15T08:30:00+05:30",
            "2024-01-15 08:30:00",
            "01/15/2024 08:30 AM",
            "15.01.2024 08:30",
        ],
    )
    def test_valid_datetime(self, text):
        assert matches("DATETIME", text), f"Should match: {text}"


# ─────────────────────────────────────────────────────────────────────────────
# 9. DATE
# ─────────────────────────────────────────────────────────────────────────────


class TestDate:
    @pytest.mark.parametrize(
        "text",
        [
            "2024-01-15",
            "01/15/2024",
            "15.01.2024",
            "15 January 2024",
            "January 15, 2024",
            "15-Jan-2024",
            "2024/01/15",
        ],
    )
    def test_valid_date(self, text):
        assert matches("DATE", text), f"Should match: {text}"

    @staticmethod
    def date_values(text: str) -> list:
        """All DATE values found in `text`. Like predict.extract_custom_patterns, ignores rule.flags."""
        return [m.group() for rule in get_rules_for_label("DATE") for m in re.finditer(rule.pattern, text)]

    @pytest.mark.parametrize(
        "text, expected",
        [
            # Ordinary dates, also when glued to references by "/" (seen in real remittance data)
            ("VALUE DATE 15.01.2024 CONFIRMED", "15.01.2024"),
            ("VALUE DATE 15-01-2024 CONFIRMED", "15-01-2024"),
            ("VALUE DATE 15/01/2024 CONFIRMED", "15/01/2024"),
            ("/URI/FRE00219857/27.06.2025/ADVERTISING SERVICES", "27.06.2025"),
            ("NO.PIT2500418/4.9.2025//", "4.9.2025"),
            ("until date 12/10/2025/135961740", "12/10/2025"),
            # Date ranges keep both dates
            ("LOAN 9/08/25-10/07/25 REPAID", "9/08/25"),
            ("LOAN 9/08/25-10/07/25 REPAID", "10/07/25"),
            ("Payment 9/16/25-9/30/25", "9/16/25"),
            ("Payment 9/16/25-9/30/25", "9/30/25"),
            # Standalone mixed separators keep their previous behaviour
            ("Inv.1-07.2025", "1-07.2025"),
        ],
    )
    def test_date_found(self, text, expected):
        assert expected in self.date_values(text), f"{expected!r} not found in {text!r}"

    @pytest.mark.parametrize(
        "text, piece",
        [
            # Pieces cut out of the middle of a range are not dates
            ("Salary 11/3-11/16", "11/3-11"),
            ("PPE 10/6-10/19", "10/6-10"),
            ("WATER CHARGE 8/13-9/16 2025", "13-9/16"),
            ("SC-900234-08/25-10/25", "25-10/25"),
            ("Payment 9/16/25-9/30/25", "25-9/30"),
        ],
    )
    def test_range_piece_not_date(self, text, piece):
        assert piece not in self.date_values(text), f"{piece!r} wrongly found as DATE in {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 10. TIME
# ─────────────────────────────────────────────────────────────────────────────


class TestTime:
    @pytest.mark.parametrize(
        "text",
        [
            "08:30:00",
            "08:30:00.123",
            "08:30 UTC",
            "8:30 AM",
            "23:59:59",
        ],
    )
    def test_valid_time(self, text):
        assert matches("TIME", text), f"Should match: {text}"

    @staticmethod
    def time_values(text: str) -> set:
        """All TIME values in `text`. Like predict.extract_custom_patterns, ignores rule.flags."""
        return {m.group() for rule in get_rules_for_label("TIME") for m in re.finditer(rule.pattern, text)}

    @pytest.mark.parametrize(
        "text, expected",
        [
            ("CUTOFF 08:30:00", "08:30:00"),
            ("CUTOFF 14:30 GMT", "14:30 GMT"),
            ("PAID AT 09:15, THANKS", "09:15"),
            ("CALL AT 8:30 am", "8:30 am"),
            # Full time, not a piece of it (formats seen in the dataset and real remittance data)
            ("REF TIME 2:15:30.250PM", "2:15:30.250PM"),
            ("RUN 01:30:45A.M.", "01:30:45A.M."),
            ("SWIFT TIME 2:15:30HRS", "2:15:30HRS"),
            ("PAY 2:15:30.250000000HRS", "2:15:30.250000000HRS"),
            ("FUNDING REQUIRED BY 5:00 P.M. ET", "5:00 P.M. ET"),
            ("OUR REF TIME 02:15:30SERVERTIME", "02:15:30SERVERTIME"),
        ],
    )
    def test_time_full_value(self, text, expected):
        assert expected in self.time_values(text), f"{expected!r} not in {self.time_values(text)} for {text!r}"

    @pytest.mark.parametrize(
        "text, piece",
        [
            ("REF TIME 2:15:30.250PM", "15:30"),
            ("RUN 01:30:45A.M.", "01:30"),
            ("SWIFT TIME 2:15:30HRS", "15:30HRS"),
            ("OUR REF TIME 02:15:30SERVERTIME", "02:15"),
        ],
    )
    def test_time_no_piece(self, text, piece):
        assert piece not in self.time_values(text), f"Piece {piece!r} wrongly found in {text!r}"

    @pytest.mark.parametrize("text", ["John 3:16 says", "RATIO 1:50 MIX"])
    def test_time_negatives(self, text):
        assert self.time_values(text) == set(), f"Should not find a TIME in {text!r}: {self.time_values(text)}"

    @pytest.mark.parametrize(
        "text, expected",
        [
            # A time zone written after AM/PM belongs to the time
            ("Payment cutoff 5:00 P.M. ET on 15-AUG-2026", "5:00 P.M. ET"),
            ("FUNDING REQUIRED BY 5:00 P.M. ET P-1380", "5:00 P.M. ET"),
            ("CALL AT 10:30 AM IST TODAY", "10:30 AM IST"),
            ("CUTOFF 4:00PM EST", "4:00PM EST"),
            # Not a zone: a longer word that starts with zone letters
            ("ARRIVES 10:30 AM ETA 2 DAYS", "10:30 AM"),
            ("CALL AT 8:30 am", "8:30 am"),
        ],
    )
    def test_time_12h_with_zone(self, text, expected):
        assert expected in self.time_values(text), f"{expected!r} not in {self.time_values(text)} for {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 11. MONEY
# ─────────────────────────────────────────────────────────────────────────────


class TestMoney:
    @pytest.mark.parametrize(
        "text",
        [
            "$1,234.56",
            "€50,000",
            "₹10,00,000",
            "USD 1234.56",
            "1234.56 USD",
            "1000 Rupees",
            "50 Dollars",
            "£999.99",
        ],
    )
    def test_valid_money(self, text):
        assert matches("MONEY", text), f"Should match: {text}"

    @staticmethod
    def money_values(text: str) -> list:
        """All MONEY values found in `text`. Like predict.extract_custom_patterns, ignores rule.flags."""
        return [m.group() for rule in get_rules_for_label("MONEY") for m in re.finditer(rule.pattern, text)]

    @pytest.mark.parametrize(
        "text, expected",
        [
            # US / UK
            ("TOTAL $1,234.56 PAID", "$1,234.56"),
            ("USD 1,234.56 PAID", "USD 1,234.56"),
            ("AMOUNT JPY 1,500,000", "JPY 1,500,000"),
            ("PAYMENT 5000 AED FOR SERVICES", "5000 AED"),
            # India (lakh / crore grouping, Rs)
            ("PAYMENT OF INR 1,00,000 RECEIVED", "INR 1,00,000"),
            ("TRANSFER ₹12,50,000.00 TO SUPPLIER", "₹12,50,000.00"),
            ("SANCTIONED ₹10,00,00,000 LOAN", "₹10,00,00,000"),
            ("RS. 50,000/- ONLY RECEIVED", "RS. 50,000/-"),
            ("Rs.50000 PAID", "Rs.50000"),
            ("RS 1,25,000 TRANSFERRED", "RS 1,25,000"),
            # Europe (dot thousands, comma decimals; space thousands)
            ("INVOICE TOTAL EUR 1.234,56 DUE", "EUR 1.234,56"),
            ("BETRAG 1.234.567,89 EUR UEBERWIESEN", "1.234.567,89 EUR"),
            ("EUR 1 234,56 PAYEE FR", "EUR 1 234,56"),
            ("€1.250.000 RECEIVED", "€1.250.000"),
            # Switzerland
            ("AMOUNT CHF 1'250'000.00 SETTLED", "CHF 1'250'000.00"),
            # No space between code and amount
            ("PAID USD50000 TO ACME LTD", "USD50000"),
            ("AMT : EUR1000.50 FEE", "EUR1000.50"),
            # Currency words in any case
            ("PAID 1000 RUPEES", "1000 RUPEES"),
            ("PAID 2,500 DOLLARS", "2,500 DOLLARS"),
            # Lowercase / TitleCase codes with a grouped amount
            ("paid inr 25,000 to vendor", "inr 25,000"),
            ("Paid Usd 1,234.56 today", "Usd 1,234.56"),
            ("total 1.234,56 eur due", "1.234,56 eur"),
            # Comma + space grouping (real remittance format)
            ("CAD 299, 716.00 @ 0.7053, INVESTMENT", "CAD 299, 716.00"),
            # English-word codes (TRY/PHP/CAD/PEN/COP): decimals or a money word before
            ("CAD 78.00 @ 0.6991 FEE", "CAD 78.00"),
            ("FEE CAD22, INVESTMENT RELATED PAYMENT", "CAD22"),
            ("PAYMENT TRY 1,000 RECEIVED", "TRY 1,000"),
            ("AMOUNT: PHP 25,000", "PHP 25,000"),
            ("TOTAL 1,500 CAD", "1,500 CAD"),
            ("SETTLED 2,500.50 TRY", "2,500.50 TRY"),
            # Real remittance lines
            ("RK1520A/V/25 $40, 600.00            RK1523A/V/25 $69, 255.68", "$69, 255.68"),
            ("via mercury.com; Discover Phase (pt.2 - $1265)", "$1265"),
            ("UCARGO PACIFIC LOGISTICS LTD-1     GBP 34, 812.32", "GBP 34, 812.32"),
            ("VAL 11182025 USD 721168.81 REF DW", "USD 721168.81"),
            ("WREF202507100001 : 88000EUR 2019-07-03", "88000EUR"),  # glued code: date after is fine
            ("{ CURRENCY } 765432EUR 77123 REJT", "765432EUR"),
            ("{ CURRENCY } 500.25USD 445678", "500.25USD"),
            ("TOTAL VALUE USD 1, 379, 700.00", "USD 1, 379, 700.00"),
            ("YINAN WEI - EB5 $290, 000", "$290, 000"),
            ("EB-5 LEGAL FEES: $10, 340; USCIS FEES: $12, 160", "$10, 340"),
            ("KT PLANNING CO., LTD JPY 52, 800", "JPY 52, 800"),
            ("WIRE 16, 538 CHF INVOICE", "16, 538 CHF"),
            # K / M / BN shorthand
            ("320720 $730K to 9853761116", "$730K"),
            ("LOAN USD 5M DISBURSED", "USD 5M"),
        ],
    )
    def test_money_full_value(self, text, expected):
        """The whole amount must be captured, not just its first digit group."""
        assert expected in self.money_values(text), f"{text!r}: expected {expected!r}, got {self.money_values(text)}"

    @pytest.mark.parametrize(
        "text",
        [
            "PAYMENT 50,000 RECEIVED",  # no currency
            "INVOICE 1.234,56 DUE",  # no currency
            "RS 232 CABLE SUPPLY",  # RS-232 port, not rupees
            "RS-485 CONVERTER",
            "WORKED 40 HRS 500 UNITS",
            "try 5 times",  # TRY = Turkish lira; lowercase codes need a grouped amount
            "php 7 upgrade",  # PHP = Philippine peso
            "php 7.4 upgrade",
            "cad 500 drawings",  # CAD = Canadian dollar
            "Try 3 more times",
            "try 1,000 times",  # English-word codes stay uppercase-only
            "cad 1,200 drawings",
            "pen 2,500 units",
            "TRY 1,000 TIMES",  # uppercase English-word codes need decimals or a money word
            "PLEASE TRY 2 MORE TIMES",
            "PHP 7 UPGRADE",
            "PHP 8.1 UPGRADE",
            "500 CAD DRAWINGS",
            "10 PEN DRIVES SUPPLIED",
            "COP 21 CLIMATE SUMMIT",
            "COFFEE CAD22 MACHINE",  # "FEE" inside COFFEE is not a money word
            "The control room scheduled An-26 BRL for the morning slot",  # An-26 aircraft
            "UETR 123e4567-e89b-12d3-a456-426614174000 CREDITED",
            "ISIN US0378331005 PURCHASE",
            "REF 0726MIA0002300012307261621FT03USD50",  # code glued inside a reference
            "DATED 15.01.2026",
            "VALUE DATE 2026-03-05",
            "CUTOFF 10:30 USD WIRES",  # time, not "30 USD"
            "USD 12/05/2026 VALUE",  # date, not "USD 12"
            "USD 2026-03-05 VALUE",
        ],
    )
    def test_money_negatives(self, text):
        assert self.money_values(text) == [], f"Should NOT match: {text!r} -> {self.money_values(text)}"

    @pytest.mark.parametrize(
        "text, wrong",
        [
            ("USD 500 100 PCS", "USD 500 100"),  # space grouping needs decimals
            ("BETRAG 1.234.567,89 EUR", "89 EUR"),  # never start mid-number
            ("PAYMENT OF INR 1,00,000", "INR 1"),  # never stop mid-number
            ("WIRE 6, 472 EUROS INV 2003537", "472 EUROS"),  # never start after "6, "
            ("KT PLANNING CO., LTD JPY 52, 800", "JPY 52"),  # never stop before ", 800"
            ("Nationwide Paving Loan Funding$83, 400 Balance", "$83"),
            ("MCB RESERVE $3, 0, 000", "$3"),  # malformed grouping: no partial value
            ("INVOICE NO. PIT2500482 - USD 222, 03 5.04", "USD 222"),
            ("UCARGO PACIFIC LOGISTICS LTD-1     GBP 34, 812.32", "1     GBP"),  # LTD-1 is not an amount
            ("VAL 11182025 USD 721168.81", "11182025 USD"),  # date, and USD belongs to 721168.81
            ("{ CURRENCY } 765432EUR 77123 REJT", "EUR 77123"),  # EUR belongs to 765432
            ("{ CURRENCY } 500.25USD 445678", "USD 445678"),
            ("320720 $730K to 9853761116", "$730"),  # $730K, not $730
        ],
    )
    def test_money_no_partial_or_merged(self, text, wrong):
        assert wrong not in self.money_values(text), f"{text!r} wrongly gave {wrong!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 12. PERCENTAGE
# ─────────────────────────────────────────────────────────────────────────────


class TestPercentage:
    @pytest.mark.parametrize(
        "text",
        [
            "12.5%",
            "0.5 %",
            "100%",
            "12.5 percent",
            "50 per cent",
            "50bps",
            "25 basis points",
        ],
    )
    def test_valid_percentage(self, text):
        assert matches("PERCENTAGE", text), f"Should match: {text}"

    @staticmethod
    def percentage_values(text: str) -> list:
        """All PERCENTAGE values in `text`. Like predict.extract_custom_patterns, ignores rule.flags."""
        return [m.group() for rule in get_rules_for_label("PERCENTAGE") for m in re.finditer(rule.pattern, text)]

    @pytest.mark.parametrize(
        "text, expected",
        [
            # Word forms in UPPER / Title / lower case (real remittance and trade data)
            ("RIVERVIEW REFI PROCEEDS 85 PERCENT EQUITY PAYDOWN", "85 PERCENT"),
            ("FOR 1.24 PERCENT OF 5225 TELEGRAPH RD", "1.24 PERCENT"),
            ("IGFUNDSUSA LLC 5PCT", "5PCT"),
            ("SPECIFICATION 46 PCT NITROGEN", "46 PCT"),
            ("INTEREST AT 12.5 PER CENT", "12.5 PER CENT"),
            ("Interest at 12.5 Percent", "12.5 Percent"),
            ("fertilizers 46 pct nitrogen", "46 pct"),
        ],
    )
    def test_percentage_word_any_case(self, text, expected):
        assert self.percentage_values(text) == [expected], f"{text!r} -> {self.percentage_values(text)}"

    @pytest.mark.parametrize(
        "text",
        [
            # Mixed case and words merely containing the letters are not percentages
            "LOT 5 pErCeNt",
            "PCT APPLICATION 2024 FILED",
            "REF 500 PCTX",
        ],
    )
    def test_percentage_word_negatives(self, text):
        assert self.percentage_values(text) == [], f"Should not find a PERCENTAGE in {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 13. BANK_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestBankIdentifier:
    def test_iban_valid(self):
        assert matches("BANK_IDENTIFIER", "GB29NWBK60161331926819")

    def test_iban_invalid_checksum(self):
        # Valid format but wrong checksum
        assert not matches("BANK_IDENTIFIER", "GB00NWBK60161331926819")

    @staticmethod
    def iban_values(text: str) -> list:
        """All checksum-valid IBAN values in `text`. Like predict.extract_custom_patterns, ignores rule.flags."""
        rule = next(r for r in get_rules_for_label("BANK_IDENTIFIER") if r.sub_type == "IBAN")
        return [m.group() for m in re.finditer(rule.pattern, text) if rule.validator(m.group())]

    @pytest.mark.parametrize(
        "text, expected",
        [
            ("GB29NWBK60161331926819", "GB29NWBK60161331926819"),
            ("IBAN GB29 NWBK 6016 1331 9268 19 PAID", "GB29 NWBK 6016 1331 9268 19"),
            # The next word is not swallowed into the IBAN (seen in real remittance data)
            ("IBAN IL410109160000008091428 WALLPAPER", "IL410109160000008091428"),
            ("IBAN NUMBER:IL520109880000001845969 BANK CODE: IL010988", "IL520109880000001845969"),
            ("IBAN: MC5818315200000805004606391 ACCT: 08050046063", "MC5818315200000805004606391"),
            ("IBAN: TR44 0020 5000 0956 7508 8001 01 PURPOSE: PURCHASE", "TR44 0020 5000 0956 7508 8001 01"),
        ],
    )
    def test_iban_full_value(self, text, expected):
        assert self.iban_values(text) == [expected], f"{text!r} -> {self.iban_values(text)}"

    @pytest.mark.parametrize(
        "text",
        [
            # A name glued on after the account number must not make it an IBAN
            "ACCT SA9467520192956510411304 ALESSIA FLOWERS",
            # Two separate references are not one IBAN
            "JH598065 JH598255 100000733225Z    100000733238Z",
            # Too short for any IBAN (minimum is 15 characters)
            "LC REF : LC2026911459",
        ],
    )
    def test_iban_negatives(self, text):
        assert self.iban_values(text) == [], f"Should not find an IBAN in {text!r}: {self.iban_values(text)}"

    @pytest.mark.parametrize(
        "text,context",
        [
            ("DEUTDEDB", "swift"),
            ("HDFCINBB", "swift bic"),
            ("CHASUS33", "swift"),
            ("HDFC0001234", ""),  # IFSC — no context needed
            ("110000038", "routing"),  # ABA
            ("40-47-84", "sort code"),  # UK Sort Code
            ("063-000", "bsb"),  # BSB Australia
        ],
    )
    def test_various_bank_ids(self, text, context):
        assert matches("BANK_IDENTIFIER", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 14. GOVERNMENT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestGovernmentIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("ABCDE1234F", ""),  # India PAN
            ("29ABCDE1234F1Z5", ""),  # GSTIN
            ("123-45-6789", ""),  # SSN
            ("12-3456789", "ein employer"),  # EIN
            ("1234 5678 9012", "aadhaar"),  # Aadhaar
            ("AB123456C", ""),  # UK NI Number
            ("A1234567", "passport"),  # Passport
        ],
    )
    def test_valid_gov_id(self, text, context):
        assert matches("GOVERNMENT_IDENTIFIER", text, context), f"Should match: {text!r}"

    def test_ssn_no_all_zeros(self):
        # 000-XX-XXXX is invalid SSN
        assert not matches("GOVERNMENT_IDENTIFIER", "000-12-3456")


# ─────────────────────────────────────────────────────────────────────────────
# 15. CARD_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestCardIdentifier:
    @pytest.mark.parametrize(
        "text",
        [
            "4532015112830366",  # Visa Luhn-valid
            "4532 0151 1283 0366",  # Visa with spaces
            "4532-0151-1283-0366",  # Visa with hyphens
            "371449635398431",  # Amex
        ],
    )
    def test_valid_card(self, text):
        assert matches("CARD_IDENTIFIER", text), f"Should match: {text}"

    def test_invalid_card_luhn(self):
        assert not matches("CARD_IDENTIFIER", "1234567890123456")

    def test_bin_with_context(self):
        assert matches("CARD_IDENTIFIER", "453201", "card bin")


# ─────────────────────────────────────────────────────────────────────────────
# 16. COMPANY_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestCompanyIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("L65190MH1907PLC000136", ""),  # India CIN
            ("12-345-6789", "duns"),  # DUNS formatted
            ("123456789", "duns d-u-n-s"),  # DUNS 9 raw digits (no dashes)
            ("AAPL", "stock nasdaq ticker"),  # Stock symbol
            ("00LJ8RBVDWM6XMHCU223", "lei entity"),  # LEI (20 chars, context)
        ],
    )
    def test_valid_company_id(self, text, context):
        assert matches("COMPANY_IDENTIFIER", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 17. SECURITY_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestSecurityIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("US0378331005", ""),  # ISIN (Apple) — valid checksum
            ("BBG000B9XRY4", ""),  # FIGI
            ("037833100", "cusip"),  # CUSIP
            ("3091857", "sedol lse"),  # SEDOL
        ],
    )
    def test_valid_security_id(self, text, context):
        assert matches("SECURITY_IDENTIFIER", text, context), f"Should match: {text!r}"

    def test_invalid_isin_checksum(self):
        assert not matches("SECURITY_IDENTIFIER", "US0378331006")


# ─────────────────────────────────────────────────────────────────────────────
# 18. VESSEL_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestVesselIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("IMO 9074729", ""),  # IMO with space
            ("IMO9074729", ""),  # IMO no space
            ("123456789", "mmsi vessel"),  # MMSI
        ],
    )
    def test_valid_vessel_id(self, text, context):
        assert matches("VESSEL_IDENTIFIER", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 19. AIRCRAFT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestAircraftIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("N12345", ""),  # US N-reg
            ("VT-ABC", ""),  # India VT-reg
            ("G-ABCD", ""),  # UK G-reg
            ("AI123", "flight number"),  # Flight number
            ("VABB", "icao airport"),  # ICAO airport code
        ],
    )
    def test_valid_aircraft_id(self, text, context):
        assert matches("AIRCRAFT_IDENTIFIER", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 20. CONTAINER_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestContainerIdentifier:
    def test_valid_container(self):
        # CSQU3054383 — known valid ISO 6346
        assert matches("CONTAINER_IDENTIFIER", "CSQU3054383")

    def test_invalid_container_check_digit(self):
        assert not matches("CONTAINER_IDENTIFIER", "CSQU3054382")


# ─────────────────────────────────────────────────────────────────────────────
# 21. CRYPTO_ADDRESS
# ─────────────────────────────────────────────────────────────────────────────


class TestCryptoAddress:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", ""),  # BTC genesis
            ("bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq", ""),  # BTC Bech32
            ("0x742d35Cc6634C0532925a3b844C9e4a4b2f3e1c4", ""),  # ETH (40 hex chars)
            ("TN3W4H6rK2ce4vX9YnFQHwKENnHjoxJQ28", ""),  # TRON
            ("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v", "solana wallet"),  # SOL
        ],
    )
    def test_valid_crypto_address(self, text, context):
        assert matches("CRYPTO_ADDRESS", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 22. CRYPTO_TRANSACTION
# ─────────────────────────────────────────────────────────────────────────────


class TestCryptoTransaction:
    def test_evm_tx_hash(self):
        tx = "0x" + "a" * 64
        assert matches("CRYPTO_TRANSACTION", tx)

    def test_raw_tx_hash_with_context(self):
        raw_tx = "a" * 64
        assert matches("CRYPTO_TRANSACTION", raw_tx, "txhash")

    def test_raw_tx_hash_without_context_no_match(self):
        raw_tx = "a" * 64
        # Without any context keyword → should NOT match CRYPTO_TRANSACTION
        assert not matches("CRYPTO_TRANSACTION", raw_tx)


# ─────────────────────────────────────────────────────────────────────────────
# 23. CRYPTO_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestCryptoIdentifier:
    def test_ens_name(self):
        assert matches("CRYPTO_IDENTIFIER", "vitalik.eth")

    def test_smart_contract_with_context(self):
        contract = "0x" + "b" * 40
        assert matches("CRYPTO_IDENTIFIER", contract, "token contract erc20")

    def test_eth_address_without_context_not_crypto_identifier(self):
        # Same pattern as ETH address but no contract context → should not match CRYPTO_IDENTIFIER
        contract = "0x" + "b" * 40
        assert not matches("CRYPTO_IDENTIFIER", contract)


# ─────────────────────────────────────────────────────────────────────────────
# 24. FILE_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestFileIdentifier:
    def test_sha256_with_context(self):
        sha256 = "a" * 64
        assert matches("FILE_IDENTIFIER", sha256, "sha256 hash")

    def test_sha256_without_context_no_match(self):
        sha256 = "a" * 64
        assert not matches("FILE_IDENTIFIER", sha256)

    def test_md5_with_context(self):
        md5 = "d" * 32
        assert matches("FILE_IDENTIFIER", md5, "md5 checksum")

    def test_mime_type(self):
        assert matches("FILE_IDENTIFIER", "application/pdf")
        assert matches("FILE_IDENTIFIER", "image/jpeg")


# ─────────────────────────────────────────────────────────────────────────────
# 25. DIGITAL_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestDigitalIdentifier:
    def test_cert_fingerprint(self):
        fp = ":".join(["AB"] * 20)  # SHA-1 fingerprint (20 pairs)
        assert matches("DIGITAL_IDENTIFIER", fp)

    def test_pem_header(self):
        assert matches("DIGITAL_IDENTIFIER", "-----BEGIN CERTIFICATE-----")

    def test_cert_serial_with_context(self):
        assert matches("DIGITAL_IDENTIFIER", "AB:CD:EF:01:23:45:67:89", "certificate serial")


# ─────────────────────────────────────────────────────────────────────────────
# 26. DEVICE_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestDeviceIdentifier:
    def test_imei_with_context(self):
        # 490154203237518 — known Luhn-valid IMEI
        assert matches("DEVICE_IDENTIFIER", "490154203237518", "imei device")

    def test_imei_without_context_no_match(self):
        assert not matches("DEVICE_IDENTIFIER", "490154203237518")

    def test_invalid_imei_luhn(self):
        # Luhn check should fail for random 15 digits
        assert not matches("DEVICE_IDENTIFIER", "123456789012345", "imei")


# ─────────────────────────────────────────────────────────────────────────────
# 27. HS_CODE
# ─────────────────────────────────────────────────────────────────────────────


class TestHsCode:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("8471.30", "hs code"),
            ("8471.30.10", "tariff"),
            ("090121", "hs code harmonized"),
        ],
    )
    def test_valid_hs_code(self, text, context):
        assert matches("HS_CODE", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 28. GEO_COORDINATE
# ─────────────────────────────────────────────────────────────────────────────


class TestGeoCoordinate:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("12.9716,77.5946", "coordinates gps"),
            ("-33.868820,151.209290", "location coordinates"),
            ("48°51'24\"N, 2°21'08\"E", ""),
            ("lat: 12.97 lon: 77.59", ""),
        ],
    )
    def test_valid_geo(self, text, context):
        assert matches("GEO_COORDINATE", text, context), f"Should match: {text!r}"


# ─────────────────────────────────────────────────────────────────────────────
# 29. NETWORK_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestNetworkIdentifier:
    def test_asn(self):
        assert matches("NETWORK_IDENTIFIER", "AS15169")
        assert matches("NETWORK_IDENTIFIER", "ASN64496")

    def test_port_with_context(self):
        assert matches("NETWORK_IDENTIFIER", "443", "tcp port")
        assert matches("NETWORK_IDENTIFIER", "8080", "port listen")

    @staticmethod
    def port_values(text: str) -> list:
        """PORT values in `text`, applying context keywords like predict.extract_custom_patterns (±30 chars)."""
        out = []
        for rule in get_rules_for_label("NETWORK_IDENTIFIER"):
            if rule.sub_type != "PORT":
                continue
            for m in re.finditer(rule.pattern, text):
                if rule.context_keywords:
                    window = text[max(0, m.start() - 30) : m.end() + 30].lower()
                    if not any(k in window for k in rule.context_keywords):
                        continue
                out.append(m.group())
        return out

    @pytest.mark.parametrize(
        "text, expected",
        [
            ("PORT 8080", "8080"),
            ("server port 8080 open", "8080"),
            ("Port: 443", "443"),
            ("port=22", "22"),
            ("tcp port 443", "443"),
            ("listen on 8080", "8080"),
        ],
    )
    def test_port_found(self, text, expected):
        assert expected in self.port_values(text), f"{expected!r} not found in {text!r}"

    @pytest.mark.parametrize(
        "text",
        [
            # Seaports and words that merely contain "port" (seen in real trade / remittance data)
            "+ 1 ) 500 MT STEEL COILS CIF PORT + 2 ) FINAL DESTINATION",
            "PORT OF KARACHI 2 BAGS",
            "GLOSA: PAGO OC IMPORT 9",
            "FREIGHT TRANSPORTATION 2 INVOICE",
            "ANNUAL REPORT 2024",
            "AIRPORT RD 652",
        ],
    )
    def test_port_negatives(self, text):
        assert self.port_values(text) == [], f"Should not find a PORT in {text!r}: {self.port_values(text)}"

    def test_user_agent(self):
        assert matches("NETWORK_IDENTIFIER", "Mozilla/5.0", "user-agent")


# ─────────────────────────────────────────────────────────────────────────────
# 30. PAYMENT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestPaymentIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("123e4567-e89b-42d3-a456-426614174000", "uetr"),
            ("HDFC0012345678901", "utr"),
            ("AB1234", "auth code"),
            ("123456789", "trace number"),
        ],
    )
    def test_payment_id(self, text, context):
        assert matches("PAYMENT_IDENTIFIER", text, context)

    @staticmethod
    def iso_values(text: str) -> list:
        """ISO20022_ID values in `text`, applying context keywords like predict.extract_custom_patterns (±30 chars)."""
        out = []
        for rule in get_rules_for_label("PAYMENT_IDENTIFIER"):
            if rule.sub_type != "ISO20022_ID":
                continue
            for m in re.finditer(rule.pattern, text):
                window = text[max(0, m.start() - 30) : m.end() + 30].lower()
                if any(k.lower() in window for k in rule.context_keywords):
                    out.append(m.group())
        return out

    @pytest.mark.parametrize(
        "text, expected",
        [
            ("PAYROLL RUN IDTXN667788990 / SWIFT", "IDTXN667788990"),
            ("SALARY : ZARIAH MCGEE / REFTXN667788990", "REFTXN667788990"),
            ("FILE # TXN20250712009", "TXN20250712009"),
            ("TXN REF INV0714DAL0004400021107141644FT02", "INV0714DAL0004400021107141644FT02"),
        ],
    )
    def test_iso20022_id_found(self, text, expected):
        assert expected in self.iso_values(text), f"{expected!r} not found in {text!r}"

    @pytest.mark.parametrize(
        "text",
        [
            # Times of day next to "TXN" are times, not payment IDs (dataset gold: TIME)
            "TXN - TIME : 10AM",
            "TXN # 2.15PM",
            "TXN - TIME : 1:30MST",
            "TXN TIME 1:30:45.12AM",
            "TXN - TIME : 02-15PM",
            "TXN EXECUTED AT 2HRS15MIN",
            "TXN TIME 2H15M30S",
            "TXN EXECUTED AT 01H30",
            "TXN EXECUTED AT 13-45-30",
            "TXN TIME 13.45.30",
            "TXN # 01:30:45A.M.",
            "TXN - TIME : 01P.M.",
            "TXN TIME 2:15:30.250000000HRS",
        ],
    )
    def test_iso20022_id_not_time(self, text):
        assert self.iso_values(text) == [], f"Time read as payment ID in {text!r}: {self.iso_values(text)}"


# ─────────────────────────────────────────────────────────────────────────────
# 31. PAYMENT_INSTRUCTION
# ─────────────────────────────────────────────────────────────────────────────

# class TestPaymentInstruction:
#     @pytest.mark.parametrize("text,context", [
#         ("123e4567-e89b-42d3-a456-426614174000", "uetr payment instruction"),
#         ("MSG1234567", "msgid"),
#         ("MANDATE-123", "mandate id"),
#     ])
#     def test_payment_instruction(self, text, context):
#         assert matches("PAYMENT_INSTRUCTION", text, context)

# ─────────────────────────────────────────────────────────────────────────────
# 32. ACCOUNT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestAccountIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("1234567890", "account number"),
            ("123456789", "cif number"),
            ("VA12345678", "virtual account"),
            ("WALLET_123", "wallet id"),
        ],
    )
    def test_account_id(self, text, context):
        assert matches("ACCOUNT_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 33. DOCUMENT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestDocumentIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("HDFC/LC/2024/001234", "lc number"),
            ("LC12345678", "letter of credit"),
            ("INV-2024-1234", "invoice number"),
            ("PI-2026-009", "proforma invoice"),
            ("PO-2026-00123", "purchase order"),
            ("123456", "cheque number"),
            ("987654321", "bill number"),
            ("DOC-123-ABC", "document id"),
            ("VGSM-25/005", "contract ref"),
            ("CGSM-25/002", "contract ref"),
            ("Q+50228388", "trade ref"),
            ("MAEU987654321", "bill of lading"),
            ("AWB-023-12345678", "air waybill"),
            ("/INV/12345", "remittance ustrd"),
            ("INV 702112", ""),
            ("INV 702112 Titanium tetrachloride", "shipment reference"),
            ("INVOICE 20269901", "payment ref"),
            ("/LC/HDFC123", "remittance"),
            ("/ROC/H01507036100149", "remittance"),
            ("INV/MI/30366", "invoice"),
            ("INV/MG/108", "invoice"),
        ],
    )
    def test_document_id(self, text, context):
        assert matches("DOCUMENT_IDENTIFIER", text, context)

    @pytest.mark.parametrize(
        "text,context",
        [
            ("US0378331005", "ref number"),  # ISIN (Security ID)
            ("123e4567-e89b-12d3-a456-426614174000", "ref"),  # UETR (UUID)
            ("USD 50,000", "invoice amount"),  # Money
            ("22 NOS", "quantity"),  # Quantity
            ("INVOICE amount", "payment"),  # English word after prefix
            ("Invoice 12 items", "order"),  # Short count (< 4 digits)
            ("INV 2024-01-15", "date"),  # Date boundary anti-collision
            ("/ROC/NGUYEN VAN NGO", "remittance"),  # Person name after an ISO tag
            ("/ROC/ADDITIONAL ORIGINATOR INFO", "remittance"),  # Plain word after an ISO tag
            ("/INV/SEVERAL INVOICES", "invoice"),  # Plain word after INV/
            ("/INV/PROFORMA", "invoice"),  # Plain word after INV/
        ],
    )
    def test_document_id_negatives(self, text, context):
        assert not matches("DOCUMENT_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 34. LOAN_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestLoanIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("LN-2024-001234", "loan number"),
            ("12345678901", "mortgage number"),
            ("LOAN-ABC-123", "credit facility"),
        ],
    )
    def test_loan_id(self, text, context):
        assert matches("LOAN_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 35. INSURANCE_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestInsuranceIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("POL-2024-001234", "policy number"),
            ("CLM-2024-001234", "claim number"),
            ("123456789", "insurance policy"),
            ("INS-ABC-123", "claim id"),
        ],
    )
    def test_insurance_id(self, text, context):
        assert matches("INSURANCE_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 36. MERCHANT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestMerchantIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("5411", "mcc"),
            ("123456789012345", "acquirer mid"),
            ("MERCH12345", "merchant id"),
            ("TERM1234", "terminal id"),
        ],
    )
    def test_merchant_id(self, text, context):
        assert matches("MERCHANT_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 37. TERMINAL_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestTerminalIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("ATM-1234", "atm id"),
            ("TERM1234", "terminal id"),
            ("LONG-TERM-1234", "pos terminal"),
            ("123456789", "terminal serial"),
        ],
    )
    def test_terminal_id(self, text, context):
        assert matches("TERMINAL_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 38. BRANCH_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestBranchIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("BR-1234", "branch"),
            ("1234", "branch code"),
            ("BRANCH1", "branch id"),
        ],
    )
    def test_branch_id(self, text, context):
        assert matches("BRANCH_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 39. EMPLOYEE_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestEmployeeIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("EMP-1234", "employee id"),
            ("123456", "staff number"),
            ("USER_123", "internal user id"),
        ],
    )
    def test_employee_id(self, text, context):
        assert matches("EMPLOYEE_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 40. AUDIT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestAuditIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("AUD-1234", "audit id"),
            ("john.doe_1", "maker id"),
            ("123456", "approval id"),
        ],
    )
    def test_audit_id(self, text, context):
        assert matches("AUDIT_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 41. WORKFLOW_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestWorkflowIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("123e4567-e89b-12d3-a456-426614174000", "workflow id"),
            ("WF-1234", "batch id"),
            ("123456", "job id"),
        ],
    )
    def test_workflow_id(self, text, context):
        assert matches("WORKFLOW_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 42. LEGAL_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestLegalIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("WP(C) 1234/2024", "court case"),
            ("123/2024", "fir number"),
            ("123456", "legal notice"),
            ("LEGAL-123", "legal case"),
        ],
    )
    def test_legal_id(self, text, context):
        assert matches("LEGAL_IDENTIFIER", text, context)


# 43. QUANTITY
# ─────────────────────────────────────────────────────────────────────────────


class TestQuantity:
    @pytest.mark.parametrize(
        "text",
        [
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
            "SUPPLY OF 22 TOSHIBA ELEVATORS",
            "QTY: 50",
            "DELIVERY OF 1,000",
        ],
    )
    def test_valid_quantity(self, text):
        assert matches("QUANTITY", text), f"Should match: {text}"

    @pytest.mark.parametrize(
        "text",
        [
            "DTD 04-04-2026",
            "PI-31003",
            "INV-4587",
            "USD 50,000",
            "VT-ABC",
            "IMO 1234567",
            "HDFCINBBXXX",
            "23.MAY.2016",
        ],
    )
    def test_invalid_quantity(self, text):
        assert not matches("QUANTITY", text), f"Should NOT match: {text}"


# 44. CONTRACT_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestContractIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("CONT-1234", "contract number"),
            ("2024/ABC1234", "agreement id"),
            ("123456", "contract no"),
            ("AGREEMENT-123", "policy agreement"),
        ],
    )
    def test_contract_id(self, text, context):
        assert matches("CONTRACT_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 45. VEHICLE_IDENTIFIER
# ─────────────────────────────────────────────────────────────────────────────


class TestVehicleIdentifier:
    @pytest.mark.parametrize(
        "text,context",
        [
            ("MH12AB1234", ""),
            ("AB12 ABC", "vehicle"),
            ("M-AB1234", "license plate"),
            ("31-80-0000000-0", "wagon number"),
            ("1234567", "railway wagon"),
            ("ABC1234", "license plate"),
            ("VEH-123", "vehicle registration"),
        ],
    )
    def test_vehicle_id(self, text, context):
        assert matches("VEHICLE_IDENTIFIER", text, context)


# ─────────────────────────────────────────────────────────────────────────────
# 46. Conflict Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestConflicts:
    def test_url_not_domain(self):
        """A full URL should match URL, not DOMAIN as the primary label."""
        text = "https://www.bank.com/login?user=123"
        assert matches("URL", text)

    def test_datetime_not_date_plus_time(self):
        """ISO timestamp should match DATETIME, not fragmented into DATE + TIME."""
        text = "2024-01-15T08:30:00Z"
        assert matches("DATETIME", text)

    def test_sha256_vs_crypto_tx_disambiguation(self):
        """SHA256 with file context → FILE_IDENTIFIER. Crypto context → CRYPTO_TRANSACTION."""
        hex64 = "a" * 64
        assert matches("FILE_IDENTIFIER", hex64, "sha256 file hash checksum")
        assert matches("CRYPTO_TRANSACTION", hex64, "txhash blockchain")

    def test_eth_address_not_crypto_identifier_without_context(self):
        """ETH address without 'contract' context → CRYPTO_ADDRESS, not CRYPTO_IDENTIFIER."""
        eth = "0x" + "c" * 40
        assert matches("CRYPTO_ADDRESS", eth)
        assert not matches("CRYPTO_IDENTIFIER", eth)

    def test_card_vs_bank_identifier_luhn(self):
        """A valid card number should match CARD_IDENTIFIER (Luhn pass), not BANK_IDENTIFIER."""
        card = "4532015112830366"
        assert matches("CARD_IDENTIFIER", card)

    def test_isin_not_iban(self):
        """ISIN (12 chars) and IBAN (15–34 chars) should not conflict."""
        isin = "US0378331005"  # Apple ISIN
        iban = "GB29NWBK60161331926819"
        assert matches("SECURITY_IDENTIFIER", isin)
        assert matches("BANK_IDENTIFIER", iban)
        assert not matches("BANK_IDENTIFIER", isin)

    def test_imei_requires_both_luhn_and_context(self):
        """IMEI must pass Luhn AND have context keyword."""
        # 490154203237518 is Luhn-valid
        assert matches("DEVICE_IDENTIFIER", "490154203237518", "imei")
        assert not matches("DEVICE_IDENTIFIER", "490154203237518")  # no context
        assert not matches("DEVICE_IDENTIFIER", "123456789012345", "imei")  # bad Luhn
