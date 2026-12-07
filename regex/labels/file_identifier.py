"""
regex/labels/file_identifier.py
─────────────────────────────────
Label: FILE_IDENTIFIER
Covers: File hashes (MD5, SHA1, SHA256), MIME types, file names.

CONFLICT MANAGEMENT:
  SHA256 (64-char hex) conflicts with CRYPTO_TRANSACTION raw tx hashes.
  RESOLUTION: Both require context keywords — CRYPTO_TRANSACTION uses
  ["txid", "txhash", "block"], FILE_IDENTIFIER uses ["sha256", "hash", "file", "checksum"].
  A bare 64-char hex without context matches neither.

Priority: MEDIUM (all hash patterns require context)
"""

from regex.base import Priority, RegexRule

# MD5 — 32 hex chars
_MD5 = r"\b[0-9a-fA-F]{32}\b"

# SHA-1 — 40 hex chars
_SHA1 = r"\b[0-9a-fA-F]{40}\b"

# SHA-256 — 64 hex chars
_SHA256 = r"\b[0-9a-fA-F]{64}\b"

# SHA-512 — 128 hex chars (unambiguous length)
_SHA512 = r"\b[0-9a-fA-F]{128}\b"

# MIME type
_MIME = (
    r"\b(?:application|text|image|audio|video|multipart|font|model|message)"
    r"/[a-zA-Z0-9][a-zA-Z0-9!\#\$&\-\^_]{0,126}\b"
)

RULES = [
    RegexRule(
        entity="FILE_IDENTIFIER",
        pattern=_SHA512,
        priority=Priority.MEDIUM,
        description="SHA-512 file hash (128 hex chars)",
        sub_type="SHA512",
        context_keywords=["sha512", "sha-512", "hash", "checksum", "file hash", "digest"],
    ),
    RegexRule(
        entity="FILE_IDENTIFIER",
        pattern=_SHA256,
        priority=Priority.MEDIUM,
        description="SHA-256 file hash (64 hex chars)",
        sub_type="SHA256",
        context_keywords=["sha256", "sha-256", "sha2", "hash", "checksum", "file hash", "digest"],
    ),
    RegexRule(
        entity="FILE_IDENTIFIER",
        pattern=_SHA1,
        priority=Priority.MEDIUM,
        description="SHA-1 file hash (40 hex chars)",
        sub_type="SHA1",
        context_keywords=["sha1", "sha-1", "hash", "checksum", "file hash", "digest"],
    ),
    RegexRule(
        entity="FILE_IDENTIFIER",
        pattern=_MD5,
        priority=Priority.MEDIUM,
        description="MD5 file hash (32 hex chars)",
        sub_type="MD5",
        context_keywords=["md5", "hash", "checksum", "file hash", "digest"],
    ),
    RegexRule(
        entity="FILE_IDENTIFIER",
        pattern=_MIME,
        priority=Priority.MEDIUM,
        description="MIME type (e.g. application/pdf, image/jpeg)",
        sub_type="MIME_TYPE",
    ),
]
