"""
regex/labels/payment_identifier.py
────────────────────────────────────
Label: PAYMENT_IDENTIFIER
Covers: Transaction ID, Payment ID, Transfer ID, UTR, UETR, EndToEndId,
        InstrId, Mandate ID, Settlement ID, Reference Number, Clearing Reference,
        Message ID, Trace Number, Confirmation Number, Authorization Number.

These are highly institution-specific. Strategy:
  - Highly structured patterns (UETR = UUID, UTR = specific format) are HIGH priority.
  - Generic alphanumeric IDs require strong context keywords.

Priority: HIGH (UETR/UUID), MEDIUM (UTR, specific formats), LOW (generic IDs)
"""

from regex.base import Priority, RegexRule

# ─── UETR (Unique End-to-End Transaction Reference) ──────────────────────────
# ISO 20022 standard: UUID v4 format
_UETR = (
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-4[0-9a-fA-F]{3}"
    r"-[89aAbB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}\b"
)

# Generic UUID (non-v4 also common in payment systems)
_UUID_GENERIC = (
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}"
    r"-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)

# ─── UTR (Unique Transaction Reference — India NEFT/RTGS/IMPS) ────────────────
# Format: Bank code (4 alpha) + Year (2) + Sequence (10–12 digits)
# e.g. HDFC0012345678901
_UTR = r"\b[A-Z]{4}\d{2}\d{10,12}\b"

# ─── SWIFT EndToEndId / InstrId / Message ID ─────────────────────────────────
# ISO 20022 IDs: up to 35 alphanumeric characters
# Must contain at least one digit or a delimiter symbol to prevent matching plain words.
# A word that is entirely a time of day is not an ID ("TXN - TIME : 10AM", "TXN # 1:30MST",
# "2HRS15MIN", "13-45-30"), and an ID never starts in the middle of a time (no ":30AM" piece).
_TIME_SUFFIX = r"(?:[AaPp]\.?[Mm]\.?|HRS?|UTC|GMT|EST|EDT|CST|CDT|MST|MDT|PST|PDT|EET|CET|IST)"
_TIME_WORD = (
    r"(?:\d{1,2}(?:[:.\-]\d{1,2}){0,2}(?:\.\d{1,9})?"
    + _TIME_SUFFIX  # 10AM 1:30:45.12AM 02-15PM 1:30MST
    + r"|\d{1,2}H(?:RS?)?(?:\d{1,2}(?:M(?:IN)?)?(?:\d{1,2}S)?)?"  # 2HRS15MIN 1H30M45S 01H30
    + r"|(?:[01]?\d|2[0-3])(?:-[0-5]\d(?:-[0-5]\d)?|\.[0-5]\d\.[0-5]\d)"  # 13-45 13-45-30 13.45.30
    + r")(?![A-Za-z0-9/\-?:().,+])"  # ...and that is the whole word
)
_ISO20022_ID = (
    r"\b(?!" + _TIME_WORD + r")(?!(?<=\d)[:.\-])(?<!\d[:.\-])"
    r"(?=[A-Za-z0-9/\-?:().,+]*[\d/\-+?:().,])[A-Za-z0-9/\-?:().,+]{4,35}\b"
)

# ─── Authorization / Confirmation / Approval Code ────────────────────────────
# Typically 6 alphanumeric chars (e.g. credit card auth code)
_AUTH_CODE = r"\b[A-Z0-9]{6}\b"

# ─── Trace / Sequence number (generic numeric) ───────────────────────────────
_TRACE_NO = r"\b\d{6,20}\b"

# ─── Mandate ID ──────────────────────────────────────────────────────────────
_MANDATE_ID = r"\b[A-Za-z0-9\-]{6,35}\b"

RULES = [
    RegexRule(
        entity="PAYMENT_IDENTIFIER",
        pattern=_UETR,
        priority=Priority.HIGH,
        description="UETR — ISO 20022 UUID v4 payment reference",
        sub_type="UETR",
        context_keywords=["uetr", "end to end", "endtoend", "transaction reference", "payment reference"],
    ),
    RegexRule(
        entity="PAYMENT_IDENTIFIER",
        pattern=_UUID_GENERIC,
        priority=Priority.HIGH,
        description="Generic UUID payment/transaction/session identifier",
        sub_type="UUID_PAYMENT",
        context_keywords=[
            "transaction id",
            "payment id",
            "transfer id",
            "txn id",
            "payment ref",
            "settlement id",
            "message id",
            "instruction id",
            "instrId",
        ],
    ),
    RegexRule(
        entity="PAYMENT_IDENTIFIER",
        pattern=_UTR,
        priority=Priority.HIGH,
        description="UTR (Unique Transaction Reference) — India NEFT/RTGS/IMPS",
        sub_type="UTR",
        context_keywords=["utr", "utr number", "neft", "rtgs", "imps", "transaction reference"],
    ),
    RegexRule(
        entity="PAYMENT_IDENTIFIER",
        pattern=_AUTH_CODE,
        priority=Priority.MEDIUM,
        description="Authorization / confirmation / approval code (6 alphanumeric)",
        sub_type="AUTH_CODE",
        context_keywords=[
            "authorization code",
            "auth code",
            "approval code",
            "confirmation code",
            "auth no",
            "authcode",
        ],
    ),
    RegexRule(
        entity="PAYMENT_IDENTIFIER",
        pattern=_ISO20022_ID,
        priority=Priority.MEDIUM,
        description="ISO 20022 payment message ID (EndToEndId, InstrId, MsgId, ClrRef)",
        sub_type="ISO20022_ID",
        context_keywords=[
            "endtoendid",
            "end to end id",
            "instrId",
            "instruction id",
            "msgid",
            "message id",
            "clearing reference",
            "clrref",
            "settlement reference",
            "mandate id",
            "payment id",
            "transfer id",
            "txn",
            "acct txn",
            "txn ref",
            "txn no",
            "transaction no",
            "transaction ref",
            "transaction number",
        ],
    ),
    RegexRule(
        entity="PAYMENT_IDENTIFIER",
        pattern=_TRACE_NO,
        priority=Priority.LOW,
        description="Trace / sequence number for payment tracking (6–20 digits)",
        sub_type="TRACE_NUMBER",
        context_keywords=[
            "trace number",
            "trace no",
            "sequence number",
            "payment trace",
            "ach trace",
            "ref number",
            "reference number",
            "confirmation number",
        ],
    ),
]
