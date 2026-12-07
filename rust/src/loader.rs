use std::collections::HashMap;
use std::fs::File;
use std::io::BufReader;
use std::path::Path;

use serde::Deserialize;

use crate::entity::CountryEntry;
use crate::metadata::{str_to_alpha2, str_to_alpha3};

/// Deserialization schema matching `lookup/data/countries_master.json`
#[derive(Debug, Deserialize)]
pub struct CountryJsonRecord {
    pub id: u16,
    pub canonical_name: String,
    pub official_name: Option<String>,
    pub alpha_2: Option<String>,
    pub alpha_3: Option<String>,
    pub numeric_code: Option<String>,
    pub is_historic: bool,
    pub withdrawal_date: Option<String>,
    pub aliases: Vec<String>,
    pub context_only_aliases: Vec<String>,
}

pub struct LoadedCountryData {
    pub countries: Vec<CountryEntry>,
    pub exact_alias_index: HashMap<String, u16>,
    pub context_only_index: HashMap<String, u16>,
    pub aho_patterns: Vec<(String, u16)>,
}

pub fn load_countries_from_json<P: AsRef<Path>>(path: P) -> Result<LoadedCountryData, Box<dyn std::error::Error>> {
    let file = File::open(path)?;
    let reader = BufReader::new(file);
    let raw_records: Vec<CountryJsonRecord> = serde_json::from_reader(reader)?;

    let mut countries = Vec::with_capacity(raw_records.len());
    let mut exact_alias_index = HashMap::new();
    let mut context_only_index = HashMap::new();
    let mut aho_patterns = Vec::new();

    for record in raw_records {
        let cid = record.id;
        let alpha_2 = record.alpha_2.as_deref().and_then(str_to_alpha2);
        let alpha_3 = record.alpha_3.as_deref().and_then(str_to_alpha3);

        let entry = CountryEntry {
            id: cid,
            canonical_name: record.canonical_name.clone(),
            official_name: record.official_name,
            alpha_2,
            alpha_3,
            numeric_code: record.numeric_code,
            is_historic: record.is_historic,
            withdrawal_date: record.withdrawal_date,
        };
        countries.push(entry);

        // Map canonical name
        let canon_lower = record.canonical_name.to_lowercase();
        exact_alias_index.insert(canon_lower.clone(), cid);
        aho_patterns.push((canon_lower, cid));

        // Map aliases
        for alias in record.aliases {
            let lower = alias.trim().to_lowercase();
            if !lower.is_empty() {
                exact_alias_index.insert(lower.clone(), cid);
                // Safe for Aho-Corasick scan
                aho_patterns.push((lower, cid));
            }
        }

        // Map context-only aliases (2-letter codes, colliding 3-letter codes)
        for ctx_alias in record.context_only_aliases {
            let lower = ctx_alias.trim().to_lowercase();
            if !lower.is_empty() {
                context_only_index.insert(lower, cid);
            }
        }
    }

    Ok(LoadedCountryData {
        countries,
        exact_alias_index,
        context_only_index,
        aho_patterns,
    })
}
