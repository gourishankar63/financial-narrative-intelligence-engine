"""
regex/labels/crypto_address.py
───────────────────────────────
Label: CRYPTO_ADDRESS
Covers: Bitcoin (P2PKH, P2SH, Bech32/SegWit), Ethereum, TRON, Solana,
        and other common blockchain wallet addresses.

Applied AFTER CRYPTO_TRANSACTION (tx hashes are longer/prefixed).
Solana address requires context keywords (Base58 subset overlaps with many tokens).

Priority: HIGH (BTC, ETH, TRON), MEDIUM (Solana with context)
"""

from regex.base import Priority, RegexRule

# Bitcoin P2PKH/P2SH (Base58Check, starts with 1 or 3, 25–34 chars)
_BTC_LEGACY = r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b"

# Bitcoin Bech32 SegWit (bc1 prefix, 39–59 lowercase alphanumeric)
_BTC_BECH32 = r"\bbc1[a-z0-9]{39,59}\b"

# Bitcoin Cash (Bech32 with bitcoincash: prefix — optional prefix)
_BCH = r"\b(?:bitcoincash:)?[qp][a-z0-9]{41}\b"

# Ethereum address (0x + 40 hex chars)
# Note: 0x + 64 hex = tx hash (handled by CRYPTO_TRANSACTION first)
_ETH = r"\b0x[0-9a-fA-F]{40}\b"

# TRON address (Base58Check starting with T, 34 chars)
_TRON = r"\bT[1-9A-HJ-NP-Za-km-z]{33}\b"

# Solana address (Base58, 32–44 chars from [1-9A-HJ-NP-Za-km-z])
# Broad pattern → requires context keywords
_SOLANA = r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b"

# Litecoin (starts with L or M, similar to BTC)
_LTC = r"\b[LM][a-km-zA-HJ-NP-Z1-9]{26,33}\b"

# Dogecoin (starts with D)
_DOGE = r"\bD[5-9A-HJ-NP-Za-km-z]{25,33}\b"

RULES = [
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_ETH,
        priority=Priority.HIGH,
        description="Ethereum / EVM wallet address (0x + 40 hex chars)",
        sub_type="ETH_ADDRESS",
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_TRON,
        priority=Priority.HIGH,
        description="TRON wallet address (T + 33 Base58 chars)",
        sub_type="TRON_ADDRESS",
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_BTC_BECH32,
        priority=Priority.HIGH,
        description="Bitcoin SegWit / Bech32 address (bc1...)",
        sub_type="BTC_BECH32",
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_BTC_LEGACY,
        priority=Priority.HIGH,
        description="Bitcoin legacy address (P2PKH starts with 1, P2SH starts with 3)",
        sub_type="BTC_LEGACY",
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_LTC,
        priority=Priority.HIGH,
        description="Litecoin address (starts with L or M)",
        sub_type="LTC_ADDRESS",
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_DOGE,
        priority=Priority.HIGH,
        description="Dogecoin address (starts with D)",
        sub_type="DOGE_ADDRESS",
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_BCH,
        priority=Priority.MEDIUM,
        description="Bitcoin Cash address (q/p prefix, optional bitcoincash: prefix)",
        sub_type="BCH_ADDRESS",
        context_keywords=["bitcoin cash", "bch", "wallet", "address"],
    ),
    RegexRule(
        entity="CRYPTO_ADDRESS",
        pattern=_SOLANA,
        priority=Priority.MEDIUM,
        description="Solana wallet address (Base58, 32–44 chars)",
        sub_type="SOLANA_ADDRESS",
        context_keywords=["solana", "sol", "wallet address", "phantom", "blockchain address"],
    ),
]
