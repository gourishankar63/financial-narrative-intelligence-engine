"""
lookup
──────
High-performance country and entity lookup package for FinBERT.
"""

from lookup.loader import find_country_by_code, load_master_countries
from lookup.rust_lookup import CountryLookupEngine

__all__ = [
    "CountryLookupEngine",
    "load_master_countries",
    "find_country_by_code",
]
