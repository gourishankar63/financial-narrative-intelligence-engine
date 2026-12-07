"""
lookup/rust_lookup.py
─────────────────────
Python interface to the compiled high-performance Rust Country Lookup Database.
Uses `ctypes` to bind directly to `libfinbert_lookup.so` with zero serialization overhead,
with an automatic pure-Python fallback if the shared library is not yet compiled.
"""

import ctypes
import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("FinBERTCountryLookup")

LOOKUP_DIR = Path(__file__).resolve().parent
REPO_ROOT = LOOKUP_DIR.parent
DEFAULT_MASTER_JSON = LOOKUP_DIR / "data" / "countries_master.json"

SO_SEARCH_PATHS = [
    REPO_ROOT / "rust" / "target" / "release" / "libfinbert_lookup.so",
    REPO_ROOT / "rust" / "target" / "debug" / "libfinbert_lookup.so",
    Path("/usr/local/lib/libfinbert_lookup.so"),
    Path("/usr/lib/libfinbert_lookup.so"),
]


class _RustLibBindings:
    """Wrapper around ctypes C-ABI functions from libfinbert_lookup.so."""

    def __init__(self, so_path: Path):
        self.lib = ctypes.CDLL(str(so_path))

        # country_lookup_new(json_path: *const c_char, entity_label: *const c_char) -> *mut c_void
        self.lib.country_lookup_new.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        self.lib.country_lookup_new.restype = ctypes.c_void_p

        # country_lookup_find(engine: *mut c_void, text: *const c_char) -> *mut c_char
        self.lib.country_lookup_find.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self.lib.country_lookup_find.restype = ctypes.c_void_p

        # country_lookup_exact(engine: *mut c_void, query: *const c_char) -> *mut c_char
        self.lib.country_lookup_exact.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self.lib.country_lookup_exact.restype = ctypes.c_void_p

        # country_lookup_free(engine: *mut c_void)
        self.lib.country_lookup_free.argtypes = [ctypes.c_void_p]
        self.lib.country_lookup_free.restype = None

        # country_lookup_free_string(str_ptr: *mut c_char)
        self.lib.country_lookup_free_string.argtypes = [ctypes.c_void_p]
        self.lib.country_lookup_free_string.restype = None


class CountryLookupEngine:
    """
    High-performance Country & Jurisdiction Lookup Engine.
    Powered by Rust Aho-Corasick automaton, O(1) HashSet, and fuzzy matching.
    """

    def __init__(
        self,
        master_json_path: Optional[str] = None,
        entity_label: str = "COUNTRY",
        prefer_rust: bool = True,
    ):
        self.master_json_path = Path(master_json_path) if master_json_path else DEFAULT_MASTER_JSON
        self.entity_label = entity_label
        self._rust_bindings: Optional[_RustLibBindings] = None
        self._rust_engine_ptr: Optional[int] = None
        self._python_fallback_db: Optional[List[Dict[str, Any]]] = None
        self._exact_map: Dict[str, Dict[str, Any]] = {}
        self._context_map: Dict[str, Dict[str, Any]] = {}
        self._patterns: List[Tuple[re.Pattern, Dict[str, Any]]] = []
        self._context_keywords: List[str] = ["origin", "country", "port", "dest", "flag", "ctry"]

        if prefer_rust:
            self._try_load_rust_backend()

        if self._rust_engine_ptr is None:
            self._init_python_fallback()

    def _try_load_rust_backend(self) -> None:
        so_path = None
        for p in SO_SEARCH_PATHS:
            if p.exists():
                so_path = p
                break

        if not so_path:
            return

        try:
            bindings = _RustLibBindings(so_path)
            json_bytes = str(self.master_json_path).encode("utf-8")
            label_bytes = self.entity_label.encode("utf-8")
            engine_ptr = bindings.lib.country_lookup_new(json_bytes, label_bytes)

            if engine_ptr:
                self._rust_bindings = bindings
                self._rust_engine_ptr = engine_ptr
                logger.info(f"Loaded Rust country lookup engine from {so_path}")
            else:
                logger.warning("Rust country_lookup_new returned null pointer.")
        except Exception as e:
            logger.warning(f"Failed to initialize Rust lookup backend: {e}. Falling back to Python.")

    def _init_python_fallback(self) -> None:
        """Pure-Python fallback engine if Rust library is not compiled."""
        if not self.master_json_path.exists():
            logger.warning(f"Master country file not found at {self.master_json_path}. Country lookup disabled.")
            self._python_fallback_db = []
            return

        with open(self.master_json_path, "r", encoding="utf-8") as f:
            self._python_fallback_db = json.load(f)

        # Pre-compile exact lowercase map and regex patterns
        self._exact_map: Dict[str, Dict[str, Any]] = {}
        self._context_map: Dict[str, Dict[str, Any]] = {}
        self._patterns: List[Tuple[re.Pattern, Dict[str, Any]]] = []

        context_kw = ["origin", "country", "port", "dest", "flag", "ctry"]
        self._context_keywords = context_kw

        for entry in self._python_fallback_db:
            canon = entry["canonical_name"].lower()
            self._exact_map[canon] = entry

            for alias in entry.get("aliases", []):
                al = alias.lower().strip()
                if al:
                    self._exact_map[al] = entry
                    if len(al) >= 4:
                        escaped = re.escape(al)
                        pat = re.compile(rf"(?<![A-Za-z0-9_-]){escaped}(?![A-Za-z0-9_-])", re.IGNORECASE)
                        self._patterns.append((pat, entry))

            for ctx_alias in entry.get("context_only_aliases", []):
                cal = ctx_alias.lower().strip()
                if cal:
                    self._context_map[cal] = entry

    @property
    def is_rust_backend(self) -> bool:
        return self._rust_engine_ptr is not None

    def find_countries(self, text: str) -> List[Dict[str, Any]]:
        """
        Scans free text and returns list of country matches with character offsets.
        """
        if not text:
            return []

        if self._rust_engine_ptr and self._rust_bindings:
            text_bytes = text.encode("utf-8")
            result_ptr = self._rust_bindings.lib.country_lookup_find(self._rust_engine_ptr, text_bytes)
            if not result_ptr:
                return []
            try:
                raw_json = ctypes.string_at(result_ptr).decode("utf-8")
                return json.loads(raw_json)
            finally:
                self._rust_bindings.lib.country_lookup_free_string(result_ptr)

        return self._find_countries_python(text)

    def _find_countries_python(self, text: str) -> List[Dict[str, Any]]:
        matches = []
        lower_text = text.lower()

        # 1. Regex pattern scan for safe aliases
        for pat, entry in self._patterns:
            for m in pat.finditer(text):
                start, end = m.start(), m.end()
                matches.append(
                    {
                        "entity": self.entity_label,
                        "sub_type": "COUNTRY",
                        "value": text[start:end],
                        "canonical_name": entry["canonical_name"],
                        "country_code": entry.get("alpha_3"),
                        "alpha_2": entry.get("alpha_2"),
                        "is_historic": entry.get("is_historic", False),
                        "match_type": "AhoCorasick",
                        "confidence": 1.0,
                        "start": start,
                        "end": end,
                    }
                )

        # 2. Context-gated scan for 2-letter codes
        for code, entry in self._context_map.items():
            pattern = re.compile(rf"\b{re.escape(code)}\b", re.IGNORECASE)
            for m in pattern.finditer(text):
                start, end = m.start(), m.end()
                win_start = max(0, start - 30)
                win_end = min(len(text), end + 30)
                window = lower_text[win_start:win_end]

                if any(kw in window for kw in self._context_keywords):
                    if not any(ex["start"] <= start and ex["end"] >= end for ex in matches):
                        matches.append(
                            {
                                "entity": self.entity_label,
                                "sub_type": "COUNTRY",
                                "value": text[start:end],
                                "canonical_name": entry["canonical_name"],
                                "country_code": entry.get("alpha_3"),
                                "alpha_2": entry.get("alpha_2"),
                                "is_historic": entry.get("is_historic", False),
                                "match_type": "ContextGated",
                                "confidence": 0.98,
                                "start": start,
                                "end": end,
                            }
                        )

        matches.sort(key=lambda m: (m["start"], -(m["end"] - m["start"])))
        # Deduplicate overlapping matches
        deduped = []
        for m in matches:
            if not any(max(m["start"], ex["start"]) < min(m["end"], ex["end"]) for ex in deduped):
                deduped.append(m)

        deduped.sort(key=lambda m: m["start"])
        return deduped

    def lookup_exact(self, query: str) -> Optional[Dict[str, Any]]:
        """Exact dictionary check for a country name or alias."""
        if not query:
            return None

        if self._rust_engine_ptr and self._rust_bindings:
            query_bytes = query.encode("utf-8")
            result_ptr = self._rust_bindings.lib.country_lookup_exact(self._rust_engine_ptr, query_bytes)
            if not result_ptr:
                return None
            try:
                raw_json = ctypes.string_at(result_ptr).decode("utf-8")
                return json.loads(raw_json)
            finally:
                self._rust_bindings.lib.country_lookup_free_string(result_ptr)

        normalized = query.strip().lower()
        entry = self._exact_map.get(normalized)
        if entry:
            return {
                "entity": self.entity_label,
                "sub_type": "COUNTRY",
                "value": query,
                "canonical_name": entry["canonical_name"],
                "country_code": entry.get("alpha_3"),
                "alpha_2": entry.get("alpha_2"),
                "is_historic": entry.get("is_historic", False),
                "match_type": "ExactHash",
                "confidence": 1.0,
                "start": 0,
                "end": len(query),
            }
        return None

    def __del__(self):
        if self._rust_engine_ptr and self._rust_bindings:
            try:
                self._rust_bindings.lib.country_lookup_free(self._rust_engine_ptr)
                self._rust_engine_ptr = None
            except Exception:
                pass
