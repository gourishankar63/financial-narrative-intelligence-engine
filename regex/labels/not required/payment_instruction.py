"""
regex/labels/payment_instruction.py
─────────────────────────────────────
Label: PAYMENT_INSTRUCTION
Covers: UETR, EndToEndId, InstrId, Mandate ID, Clearing Reference,
        Settlement Reference — specifically as ISO 20022 / SWIFT payment instructions.

Note: This overlaps intentionally with PAYMENT_IDENTIFIER but carries a
      more specific semantic meaning (these are the instruction/routing fields
      of a payment message, not just any reference number).
      Disambiguated via more specific context keywords.

Priority: HIGH (UETR), MEDIUM (others with strong context)
"""

from regex.base import Priority, RegexRule

# UETR: UUID v4
_UETR = (
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-4[0-9a-fA-F]{3}"
    r"-[89aAbB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}\b"
)

# ISO 20022 message field IDs (up to 35 chars, alphanumeric + limited specials)
_ISO20022_FIELD = r"\b[A-Za-z0-9/\-?:().,+]{4,35}\b"

# Mandate ID — direct debit mandate reference
_MANDATE = r"\b[A-Za-z0-9\-]{6,35}\b"

RULES = [
    RegexRule(
        entity="PAYMENT_INSTRUCTION",
        pattern=_UETR,
        priority=Priority.HIGH,
        description="UETR in a payment instruction context (UUID v4, ISO 20022)",
        sub_type="UETR_INSTR",
        context_keywords=["uetr", "end-to-end", "payment instruction", "swift gpi", "gpi"],
    ),
    RegexRule(
        entity="PAYMENT_INSTRUCTION",
        pattern=_ISO20022_FIELD,
        priority=Priority.MEDIUM,
        description="ISO 20022 payment instruction field (EndToEndId, InstrId, MsgId)",
        sub_type="ISO20022_FIELD",
        context_keywords=[
            "endtoendid",
            "instrId",
            "instruction id",
            "msgid",
            "clearing reference",
            "settlement reference",
            "clrref",
            "payment instruction",
        ],
    ),
    RegexRule(
        entity="PAYMENT_INSTRUCTION",
        pattern=_MANDATE,
        priority=Priority.MEDIUM,
        description="Mandate ID for direct debit or recurring payment instruction",
        sub_type="MANDATE_ID",
        context_keywords=[
            "mandate id",
            "mandate",
            "direct debit mandate",
            "sepa mandate",
            "nach mandate",
            "ecs mandate",
        ],
    ),
]
