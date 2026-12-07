"""
lookup/loader.py
────────────────
Utilities to load, query, and filter master country lookup data in Python.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

LOOKUP_DIR = Path(__file__).resolve().parent
DEFAULT_MASTER_FILE = LOOKUP_DIR / "data" / "countries_master.json"


def load_master_countries(json_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Loads all country records from countries_master.json."""
    path = json_path or DEFAULT_MASTER_FILE
    if not path.exists():
        raise FileNotFoundError(f"Master country file not found at {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def find_country_by_code(code: str, countries: Optional[List[Dict[str, Any]]] = None) -> Optional[Dict[str, Any]]:
    """Looks up country by ISO Alpha-2 or Alpha-3 code."""
    data = countries or load_master_countries()
    target = code.strip().upper()
    for entry in data:
        if entry.get("alpha_2") == target or entry.get("alpha_3") == target:
            return entry
    return None
