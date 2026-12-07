"""
regex/labels/crypto_transaction.py
────────────────────────────────────
Label: CRYPTO_TRANSACTION
Covers: Transaction hashes (EVM 0x-prefixed 64-char hex, raw 64-char hex),
        block numbers.

Applied BEFORE CRYPTO_ADDRESS and FILE_IDENTIFIER.
- EVM tx hashes have 0x prefix → no context needed
- Raw 64-char hex without prefix → requires context keywords to avoid
  conflict with SHA256 file hashes

Priority: HIGH (0x-prefix variant), MEDIUM (raw hex with context)
"""

from regex.base import Priority, RegexRule

# EVM transaction hash: 0x + 64 hex chars (Ethereum, BSC, Polygon, etc.)
_EVM_TX = r"\b0x[0-9a-fA-F]{64}\b"

# Raw 64-char hex (Bitcoin TXID, non-EVM chains)
# Requires context to distinguish from SHA256 file hashes
_RAW_TX = r"\b[0-9a-fA-F]{64}\b"

# Block number — large integer with explicit context required
_BLOCK_NUMBER = r"\b(?:[1-9]\d{5,9})\b"

RULES = [
    RegexRule(
        entity="CRYPTO_TRANSACTION",
        pattern=_EVM_TX,
        priority=Priority.HIGH,
        description="EVM transaction hash (0x + 64 hex chars)",
        sub_type="EVM_TX_HASH",
    ),
    RegexRule(
        entity="CRYPTO_TRANSACTION",
        pattern=_RAW_TX,
        priority=Priority.MEDIUM,
        description="Raw 64-char hex transaction hash (Bitcoin TXID, etc.)",
        sub_type="RAW_TX_HASH",
        context_keywords=["txid", "txhash", "tx hash", "transaction hash", "transaction id", "blockhash", "block hash"],
    ),
    RegexRule(
        entity="CRYPTO_TRANSACTION",
        pattern=_BLOCK_NUMBER,
        priority=Priority.LOW,
        description="Blockchain block number (6–10 digit integer)",
        sub_type="BLOCK_NUMBER",
        context_keywords=["block number", "blockheight", "block height", "block #", "confirmed block"],
    ),
]
