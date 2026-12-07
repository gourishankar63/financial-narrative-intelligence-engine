"""
regex/labels/document_identifier.py
─────────────────────────────────────
Label: DOCUMENT_IDENTIFIER
Covers: Invoice Number, Purchase Order Number, Cheque Number, Bill Number,
        Receipt Number, LC (Letter of Credit) Number, Proforma Invoice,
        Transport Documents (B/L, Air Waybill), Trade / Contract References,
        ISO 20022 slash-tagged remittance references.

Optimized for:
- ISO 20022 remittanceInformation.unstructured (Ustrd / RefrdDocInf)
- SWIFT MT700 trade finance fields (Fields 20, 21, 45A, 46A, 47A)

Priority: HIGH (tagged / prefixed document IDs), MEDIUM (cheque & transport IDs), LOW (generic/numeric with context)
"""

from regex.base import Priority, RegexRule

# ─── Context Keyword Lists ───────────────────────────────────────────────────

INVOICE_CTX = [
    "invoice",
    "invoice no",
    "invoice number",
    "inv no",
    "inv#",
    "inv.",
    "proforma",
    "proforma invoice",
    "pi no",
    "pi#",
    "tax invoice",
]

PO_CTX = ["purchase order", "po number", "po no", "po#", "p.o.", "order no", "order number", "order#"]

BILL_CTX = ["bill", "bill no", "bill number", "bill ref"]

RECEIPT_CTX = ["receipt", "receipt no", "receipt number", "credit note", "debit note", "cn no", "dn no"]

CHEQUE_CTX = ["cheque", "check", "cheque number", "check number", "chq no", "chq#", "cheque no", "micr"]

LC_CTX = [
    "letter of credit",
    "lc number",
    "lc no",
    "l/c",
    "documentary credit",
    "credit number",
    "dc number",
    "doc credit",
]

TRADE_CTX = [
    "contract",
    "contract no",
    "contract number",
    "agreement",
    "trade ref",
    "reference",
    "ref no",
    "ref#",
    "document reference",
    "contract ref",
    "document id",
    "document no",
    "document number",
]

TRANSPORT_CTX = [
    "bill of lading",
    "b/l",
    "bl no",
    "bl number",
    "air waybill",
    "awb",
    "awb no",
    "awb number",
    "consignment note",
    "transport document",
]

ISO_TAG_CTX = ["rmtinf", "ustrd", "remittance", "payment", "ref", "inv", "po", "roc", "ctr"]


# ─── High-Confidence Patterns ─────────────────────────────────────────────────

# 1. ISO 20022 Slash-Tagged Remittance References: /INV/12345, /PO/PO9988, /ROC/REF123, /CN/CN01
#    The value must contain a digit, so plain words after a tag (/ROC/NGUYEN, /INV/SEVERAL) are not IDs.
_ISO_SLASH_TAG = (
    r"/(?:INV|PO|CORD|ROC|CTR|CN|DN|RADM|LC|BL|AWB)/"
    r"(?=[A-Za-z0-9\-_]*\d)"
    r"[A-Za-z0-9\-_]{2,30}"
)

# 2. Letter of Credit Number (MT700 Field 20 / 21)
_LC_NUMBER = (
    r"\b(?:"
    r"[A-Z]{2,10}[/-]?(?:LC|DC)[/-]?\d{2,4}[/-]?\d{3,10}"
    r"|(?:LC|DC)[/-]?\d{5,12}"
    r")\b"
)

# 3. Invoice & Proforma Invoice Number
#    The number must contain a digit, so INV/SEVERAL or INV/PROFORMA are not IDs (INV/MI/30366 still is).
_INVOICE_NUMBER = r"\b(?:INVOICE|PROFORMA|INV|PI)(?=[-/]?[A-Z0-9-/]{0,26}\d)(?:[-/]?\d|[-/][A-Z0-9])[A-Z0-9-/]{1,25}\b"
_SPACE_INVOICE_NUMBER = r"(?<![A-Za-z0-9-])(?:INV|INVOICE)[ \t]+\d{4,12}(?![A-Za-z0-9-])"

# 4. Purchase Order Number
_PO_NUMBER = r"\b(?:PO|P\.O\.|CORD)(?:[-/]?\d|[-/][A-Z0-9])[A-Z0-9-/]{1,25}\b"

# 5. Bill & Receipt Number
_BILL_RECEIPT_NUMBER = r"\b(?:BILL|BL|B/L|RCT|RCPT|RECEIPT)(?:[-/]?\d|[-/][A-Z0-9])[A-Z0-9-/]{1,25}\b"

# 6. Transport Documents (Bill of Lading & Air Waybill)
_TRANSPORT_DOC = (
    r"\b(?:"
    r"AWB[-/ ]?\d{3}[-/ ]?\d{8}"
    r"|[A-Z]{4}\d{8,12}"
    r")\b"
)

# 7. Trade Finance & Contract References (MT700 Field 45A/46A)
# Supports formats like: VGSM-25/005, CGSM-25/002, Q+50228388, REF+123456
_TRADE_REFERENCE = (
    r"\b[A-Z]{1,10}"
    r"[-/+]"
    r"\d{2,10}"
    r"(?:[-/+][A-Z0-9]{1,10}){0,3}\b"
)

# 8. Cheque Number (India 6-digit MICR line, 6-8 digit international)
_CHEQUE_NUMBER = r"(?<![A-Za-z0-9-])\d{6,8}(?![A-Za-z0-9-])"

# 9. Pure Numeric Document Number (with strict context)
_NUMERIC_DOC = r"(?<![A-Za-z0-9-])\d{6,16}(?![A-Za-z0-9-])"

# Common currency codes to prevent false positive matching on money values
_CURRENCY_CODES = (
    r"USD|EUR|GBP|INR|AUD|CAD|SGD|JPY|CHF|HKD|CNY|SEK|NOK|NZD|"
    r"MXN|BRL|RUB|KRW|TRY|SAR|AED|THB|IDR|MYR|PHP|VND"
)

# 10. Generic Alphanumeric Document Identifier (Fallback with negative lookaheads)
_GENERIC_DOC = (
    r"(?<![A-Za-z0-9-])"  # Hyphen-aware start boundary
    r"(?!" + _CURRENCY_CODES + r"\b)"  # Exclude Currency prefixes (e.g. USD 50,000)
    r"(?![0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12})"  # Exclude UUID / UETR
    r"(?![A-Z]{2}[A-Z0-9]{9}\d\b)"  # Exclude ISIN
    r"(?=[A-Z0-9-/]{5,30}(?![A-Za-z0-9-]))"  # Hyphen-aware length bound 5-30
    r"(?=[A-Z0-9-/]*[A-Z])"  # Must contain at least one letter
    r"(?=[A-Z0-9-/]*\d)"  # Must contain at least one digit
    r"[A-Z0-9]+(?:[-/][A-Z0-9]+){0,4}"
    r"(?![A-Za-z0-9-])"  # Hyphen-aware end boundary
)

RULES = [
    # ISO 20022 Slash Tag
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_ISO_SLASH_TAG,
        priority=Priority.HIGH,
        sub_type="ISO_SLASH_TAG",
        description="ISO 20022 slash-tagged document reference (/INV/..., /PO/...)",
        context_keywords=ISO_TAG_CTX,
    ),
    # Letter of Credit
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_LC_NUMBER,
        priority=Priority.HIGH,
        sub_type="LC_NUMBER",
        description="Letter of Credit / Documentary Credit number",
        context_keywords=LC_CTX,
    ),
    # Invoice / Proforma
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_INVOICE_NUMBER,
        priority=Priority.HIGH,
        sub_type="INVOICE_NUMBER",
        description="Invoice or Proforma Invoice number",
        context_keywords=INVOICE_CTX,
    ),
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_SPACE_INVOICE_NUMBER,
        priority=Priority.HIGH,
        sub_type="INVOICE_NUMBER",
        description="Space-delimited Invoice number (e.g. INV 702112)",
    ),
    # Purchase Order
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_PO_NUMBER,
        priority=Priority.HIGH,
        sub_type="PO_NUMBER",
        description="Purchase order or customer order number",
        context_keywords=PO_CTX,
    ),
    # Bill / Receipt
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_BILL_RECEIPT_NUMBER,
        priority=Priority.HIGH,
        sub_type="BILL_RECEIPT_NUMBER",
        description="Bill or receipt number",
        context_keywords=BILL_CTX + RECEIPT_CTX,
    ),
    # Transport Document
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_TRANSPORT_DOC,
        priority=Priority.HIGH,
        sub_type="TRANSPORT_DOC",
        description="Transport document number (Ocean B/L, Air Waybill)",
        context_keywords=TRANSPORT_CTX,
    ),
    # Trade Reference
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_TRADE_REFERENCE,
        priority=Priority.HIGH,
        sub_type="TRADE_REFERENCE",
        description="Trade or contract reference number",
        context_keywords=TRADE_CTX + INVOICE_CTX + PO_CTX,
    ),
    # Cheque Number
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_CHEQUE_NUMBER,
        priority=Priority.MEDIUM,
        sub_type="CHEQUE_NUMBER",
        description="Cheque number (6-8 digits)",
        context_keywords=CHEQUE_CTX,
    ),
    # Numeric Document Number
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_NUMERIC_DOC,
        priority=Priority.LOW,
        sub_type="NUMERIC_DOCUMENT",
        description="Numeric document identifier",
        context_keywords=INVOICE_CTX + PO_CTX + BILL_CTX + RECEIPT_CTX,
    ),
    # Generic Alphanumeric Fallback
    RegexRule(
        entity="DOCUMENT_IDENTIFIER",
        pattern=_GENERIC_DOC,
        priority=Priority.LOW,
        sub_type="GENERIC_DOCUMENT",
        description="Generic alphanumeric document identifier",
        context_keywords=INVOICE_CTX + PO_CTX + BILL_CTX + RECEIPT_CTX + TRADE_CTX + TRANSPORT_CTX,
    ),
]
