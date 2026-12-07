"""
regex/labels/crypto_identifier.py
───────────────────────────────────
Label: CRYPTO_IDENTIFIER
Covers: Smart contract addresses, token contracts, NFT contracts,
        ENS names, validator addresses.

EVM smart contracts share the same pattern as ETH wallet addresses
(0x + 40 hex chars) — disambiguated by context_keywords.
ENS names (.eth domain) are distinctly different.

Applied AFTER CRYPTO_ADDRESS.
Priority: HIGH (ENS), MEDIUM (contract addresses with context)
"""

from regex.base import Priority, RegexRule

# EVM smart contract / token contract / NFT contract
# Same pattern as ETH address — context required to distinguish from wallet
_EVM_CONTRACT = r"\b0x[0-9a-fA-F]{40}\b"

# ENS name  e.g. vitalik.eth, dao.eth
_ENS = r"\b[a-zA-Z0-9][a-zA-Z0-9\-]{0,61}[a-zA-Z0-9]?\.eth\b"

# Solana program / validator address (same Base58 as wallet, needs context)
_SOL_PROGRAM = r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b"

RULES = [
    RegexRule(
        entity="CRYPTO_IDENTIFIER",
        pattern=_ENS,
        priority=Priority.HIGH,
        description="ENS name (Ethereum Name Service, e.g. vitalik.eth)",
        sub_type="ENS_NAME",
    ),
    RegexRule(
        entity="CRYPTO_IDENTIFIER",
        pattern=_EVM_CONTRACT,
        priority=Priority.MEDIUM,
        description="EVM smart contract / token contract / NFT contract address (0x + 40 hex)",
        sub_type="EVM_CONTRACT",
        context_keywords=[
            "contract",
            "token contract",
            "nft contract",
            "smart contract",
            "erc20",
            "erc721",
            "erc1155",
            "deployed",
            "token address",
        ],
    ),
    RegexRule(
        entity="CRYPTO_IDENTIFIER",
        pattern=_SOL_PROGRAM,
        priority=Priority.LOW,
        description="Solana program / validator address (Base58, 32–44 chars)",
        sub_type="SOL_PROGRAM",
        context_keywords=["program id", "program address", "validator", "stake account", "solana contract"],
    ),
]
