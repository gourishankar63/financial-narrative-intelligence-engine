#!/usr/bin/env python3
"""
scripts/build_country_lookup.py
───────────────────────────────
Builds and updates the canonical master country lookup database (`lookup/data/countries_master.json`)
by harmonizing and deduplicating data from:
  1. REST Countries dataset (`lookup/data/countries.json`)
  2. pycountry.countries (ISO 3166-1)
  3. pycountry.historic_countries (ISO 3166-3)
  4. Optional enterprise overrides (`lookup/data/custom_countries.json`)

Features:
  - Dual-key alignment (ISO Alpha-3 primary, Alpha-2 secondary)
  - Inverted-comma expansion (e.g., "Iran, Islamic Republic of" -> "Islamic Republic of Iran", "Iran")
  - Automatic ASCII unaccented variant generation (e.g., "Côte d'Ivoire" -> "Cote d'Ivoire")
  - Zero-false-positive collision partitioning (2-letter codes and English-word-colliding
    3-letter codes are strictly placed into `context_only_aliases`)
"""

import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Set

try:
    import pycountry
except ImportError:
    pycountry = None

ROOT_DIR = Path(__file__).resolve().parent.parent
REST_COUNTRIES_FILE = ROOT_DIR / "lookup" / "data" / "countries.json"
MASTER_OUTPUT_FILE = ROOT_DIR / "lookup" / "data" / "countries_master.json"
CUSTOM_OVERRIDES_FILE = ROOT_DIR / "lookup" / "data" / "custom_countries.json"

# Ambiguous 3-letter ISO codes that collide directly with common English words or finance terms
COLLIDING_3_LETTER_CODES = {
    "AND", "ARE", "BEN", "BOL", "BRA", "CAN", "CIN", "COL", "COM", "CUB", "DIN", "DOC", "DOM",
    "FIN", "FOR", "GEO", "GIN", "JAM", "NOR", "PAN", "PER", "PIN", "SEN", "SOM", "SUR", "TIN", "TON", "VAT",
}


def remove_accents(s: str) -> str:
    """Strip diacritics and return plain ASCII equivalent."""
    nfkd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfkd if unicodedata.category(c) != "Mn")


def clean_string(s: str) -> str:
    """Normalize whitespace, dashes, quotes and zero-width artifacts."""
    if not s:
        return ""
    s = s.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
    s = re.sub(r"[\u2010-\u2015\u2212\ufe63\uff0d]", "-", s)
    s = re.sub(r"[\u2018\u2019\u201a\u201b`\u2032]", "'", s)
    s = re.sub(r"[\u201c\u201d\u201e\u201f\u2033]", '"', s)
    s = re.sub(r"\s+", " ", s).strip()
    return unicodedata.normalize("NFKC", s)


def expand_name_variants(raw_name: str) -> Set[str]:
    """
    Expands a single raw country name into all safe aliases:
    - Original cleaned name
    - ASCII-folded unaccented version
    - Un-inverted comma forms ('Iran, Islamic Republic of' -> 'Islamic Republic of Iran', 'Iran')
    - Parentheses stripped ('Korea (Republic of)' -> 'Republic of Korea', 'Korea')
    """
    variants: Set[str] = set()
    cleaned = clean_string(raw_name)
    if not cleaned or len(cleaned) < 2:
        return variants

    variants.add(cleaned)
    unaccented = remove_accents(cleaned)
    if unaccented and unaccented != cleaned:
        variants.add(unaccented)

    # Inverted comma resolution: "Name, Qualifier of" -> "Qualifier of Name" and "Name"
    if "," in cleaned:
        parts = [p.strip() for p in cleaned.split(",") if p.strip()]
        if len(parts) == 2:
            base, qualifier = parts[0], parts[1]
            variants.add(base)
            variants.add(f"{qualifier} {base}")
            unacc_base = remove_accents(base)
            if unacc_base:
                variants.add(unacc_base)

    # Parentheses resolution: "Name (Qualifier)"
    if "(" in cleaned and ")" in cleaned:
        stripped_paren = re.sub(r"\s*\([^)]*\)", "", cleaned).strip()
        if stripped_paren and len(stripped_paren) >= 3:
            variants.add(stripped_paren)
            unacc_paren = remove_accents(stripped_paren)
            if unacc_paren:
                variants.add(unacc_paren)

        # Content inside parentheses if it looks like an official qualifier: "Korea (Republic of)" -> "Republic of Korea"
        match = re.search(r"\(([^)]+)\)", cleaned)
        if match:
            inside = match.group(1).strip()
            outside = re.sub(r"\s*\([^)]*\)", "", cleaned).strip()
            if outside:
                variants.add(f"{inside} {outside}")

    return {v for v in variants if len(v) >= 2}


def build_country_master_database() -> List[Dict[str, Any]]:
    """Loads REST countries and pycountry, reconciles entities, and builds master dataset."""
    countries_map: Dict[str, Dict[str, Any]] = {}  # Key: alpha_3 or fallback ID

    # 1. Load REST Countries JSON
    if not REST_COUNTRIES_FILE.exists():
        raise FileNotFoundError(f"REST Countries dataset missing at {REST_COUNTRIES_FILE}")

    with open(REST_COUNTRIES_FILE, "r", encoding="utf-8") as f:
        rest_data = json.load(f)

    for item in rest_data:
        cca3 = item.get("cca3") or ""
        cca2 = item.get("cca2") or ""
        ccn3 = item.get("ccn3") or ""
        name_obj = item.get("name", {})
        common_name = clean_string(name_obj.get("common", ""))
        official_name = clean_string(name_obj.get("official", ""))

        if not common_name and not official_name:
            continue

        cid = cca3 if cca3 else (cca2 if cca2 else common_name.upper())

        aliases_set: Set[str] = set()
        context_only_set: Set[str] = set()

        # Add common and official names
        if common_name:
            aliases_set.update(expand_name_variants(common_name))
        if official_name:
            aliases_set.update(expand_name_variants(official_name))

        # Add altSpellings
        for alt in item.get("altSpellings", []):
            clean_alt = clean_string(alt)
            if len(clean_alt) == 2:
                context_only_set.add(clean_alt.upper())
            elif clean_alt.upper() in COLLIDING_3_LETTER_CODES:
                context_only_set.add(clean_alt.upper())
            else:
                aliases_set.update(expand_name_variants(clean_alt))

        # Add native names
        for _lang_code, native_entry in name_obj.get("native", {}).items():
            if isinstance(native_entry, dict):
                if native_entry.get("common"):
                    aliases_set.update(expand_name_variants(native_entry["common"]))
                if native_entry.get("official"):
                    aliases_set.update(expand_name_variants(native_entry["official"]))

        # Add translations
        for _lang_code, trans_entry in item.get("translations", {}).items():
            if isinstance(trans_entry, dict):
                if trans_entry.get("common"):
                    aliases_set.update(expand_name_variants(trans_entry["common"]))
                if trans_entry.get("official"):
                    aliases_set.update(expand_name_variants(trans_entry["official"]))

        # ISO Codes handling
        if cca2:
            context_only_set.add(cca2.upper())
        if cca3:
            if cca3.upper() in COLLIDING_3_LETTER_CODES:
                context_only_set.add(cca3.upper())
            else:
                aliases_set.add(cca3.upper())

        countries_map[cid] = {
            "canonical_name": common_name if common_name else official_name,
            "official_name": official_name if official_name else common_name,
            "alpha_2": cca2.upper() if cca2 else None,
            "alpha_3": cca3.upper() if cca3 else None,
            "numeric_code": ccn3 if ccn3 else None,
            "is_historic": False,
            "withdrawal_date": None,
            "aliases": aliases_set,
            "context_only_aliases": context_only_set,
        }

    # 2. Enrich with pycountry.countries (ISO 3166-1)
    if pycountry:
        for c in pycountry.countries:
            a3 = getattr(c, "alpha_3", None)
            a2 = getattr(c, "alpha_2", None)
            c_name = getattr(c, "name", "")
            c_official = getattr(c, "official_name", "")
            c_common = getattr(c, "common_name", "")

            # Align with existing record
            matched_rec = None
            if a3 and a3 in countries_map:
                matched_rec = countries_map[a3]
            elif a2:
                for rec in countries_map.values():
                    if rec.get("alpha_2") == a2:
                        matched_rec = rec
                        break

            if matched_rec:
                if c_name:
                    matched_rec["aliases"].update(expand_name_variants(c_name))
                if c_official:
                    matched_rec["aliases"].update(expand_name_variants(c_official))
                if c_common:
                    matched_rec["aliases"].update(expand_name_variants(c_common))
            else:
                # Add as new entity
                cid = a3 if a3 else (a2 if a2 else clean_string(c_name).upper())
                aliases_set = set()
                context_set = set()
                if c_name:
                    aliases_set.update(expand_name_variants(c_name))
                if c_official:
                    aliases_set.update(expand_name_variants(c_official))
                if c_common:
                    aliases_set.update(expand_name_variants(c_common))
                if a2:
                    context_set.add(a2.upper())
                if a3:
                    if a3.upper() in COLLIDING_3_LETTER_CODES:
                        context_set.add(a3.upper())
                    else:
                        aliases_set.add(a3.upper())

                countries_map[cid] = {
                    "canonical_name": c_name,
                    "official_name": c_official if c_official else c_name,
                    "alpha_2": a2.upper() if a2 else None,
                    "alpha_3": a3.upper() if a3 else None,
                    "numeric_code": getattr(c, "numeric", None),
                    "is_historic": False,
                    "withdrawal_date": None,
                    "aliases": aliases_set,
                    "context_only_aliases": context_set,
                }

        # 3. Enrich with pycountry.historic_countries (ISO 3166-3)
        for hc in pycountry.historic_countries:
            a3 = getattr(hc, "alpha_3", None)
            hc_name = getattr(hc, "name", "")
            withdrawal = getattr(hc, "withdrawal_date", None)
            a4 = getattr(hc, "alpha_4", None)

            # Resolve comma names e.g. "USSR, Union of Soviet Socialist Republics"
            if "," in hc_name:
                parts = [p.strip() for p in hc_name.split(",", 1)]
                hc_canonical = parts[0]
                hc_official = parts[1]
            else:
                hc_canonical = hc_name
                hc_official = hc_name

            cid = a3 if a3 else clean_string(hc_canonical).upper()
            aliases_set = set()
            context_set = set()
            if hc_name:
                aliases_set.update(expand_name_variants(hc_name))
            if hc_canonical:
                aliases_set.update(expand_name_variants(hc_canonical))
            if hc_official:
                aliases_set.update(expand_name_variants(hc_official))
            if a4:
                aliases_set.add(a4.upper())
            if a3:
                if a3.upper() in COLLIDING_3_LETTER_CODES:
                    context_set.add(a3.upper())
                else:
                    aliases_set.add(a3.upper())

            if cid in countries_map:
                countries_map[cid]["is_historic"] = True
                countries_map[cid]["withdrawal_date"] = withdrawal
                countries_map[cid]["aliases"].update(aliases_set)
                countries_map[cid]["context_only_aliases"].update(context_set)
                if not countries_map[cid].get("canonical_name"):
                    countries_map[cid]["canonical_name"] = hc_canonical
            else:
                countries_map[cid] = {
                    "canonical_name": hc_canonical,
                    "official_name": hc_official if hc_official else hc_canonical,
                    "alpha_2": None,
                    "alpha_3": a3.upper() if a3 else None,
                    "numeric_code": getattr(hc, "numeric", None),
                    "is_historic": True,
                    "withdrawal_date": withdrawal,
                    "aliases": aliases_set,
                    "context_only_aliases": context_set,
                }

    # 4. Ingest Optional Custom Enterprise Overrides
    if CUSTOM_OVERRIDES_FILE.exists():
        with open(CUSTOM_OVERRIDES_FILE, "r", encoding="utf-8") as f:
            overrides = json.load(f)
        for ov in overrides:
            cid = ov.get("id") or ov.get("alpha_3")
            if cid and cid in countries_map:
                for a in ov.get("aliases", []):
                    countries_map[cid]["aliases"].update(expand_name_variants(a))
                for ca in ov.get("context_only_aliases", []):
                    countries_map[cid]["context_only_aliases"].add(ca.upper())

    # 5. Format, Sort and Assign Compact Numeric IDs
    sorted_countries = sorted(countries_map.values(), key=lambda x: x["canonical_name"].lower())
    result: List[Dict[str, Any]] = []

    for idx, entry in enumerate(sorted_countries, 1):
        # Filter aliases: ensure 2-letter codes stay in context_only_aliases
        clean_aliases = sorted(
            list(
                {
                    a
                    for a in entry["aliases"]
                    if len(a) >= 3 and a.upper() not in COLLIDING_3_LETTER_CODES
                }
            )
        )
        clean_context = sorted(list(entry["context_only_aliases"]))

        result.append(
            {
                "id": idx,
                "canonical_name": entry["canonical_name"],
                "official_name": entry["official_name"],
                "alpha_2": entry["alpha_2"],
                "alpha_3": entry["alpha_3"],
                "numeric_code": entry["numeric_code"],
                "is_historic": entry["is_historic"],
                "withdrawal_date": entry["withdrawal_date"],
                "aliases": clean_aliases,
                "context_only_aliases": clean_context,
            }
        )

    return result


def main():
    print(f"Building master country database from {REST_COUNTRIES_FILE}...")
    master_records = build_country_master_database()

    MASTER_OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MASTER_OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(master_records, f, indent=2, ensure_ascii=False)

    total_aliases = sum(len(r["aliases"]) for r in master_records)
    print(f"Successfully compiled {len(master_records)} countries with {total_aliases} aliases.")
    print(f"Saved master file to: {MASTER_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
