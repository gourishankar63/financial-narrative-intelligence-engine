use serde::{Deserialize, Serialize};

use crate::entity_type::MatchType;
use crate::metadata::{alpha2_to_string, alpha3_to_string, Alpha2, Alpha3};

/// Lean in-memory canonical country entity (~90 bytes per record)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CountryEntry {
    pub id: u16,
    pub canonical_name: String,
    pub official_name: Option<String>,
    pub alpha_2: Option<Alpha2>,
    pub alpha_3: Option<Alpha3>,
    pub numeric_code: Option<String>,
    pub is_historic: bool,
    pub withdrawal_date: Option<String>,
}

impl CountryEntry {
    pub fn alpha_2_str(&self) -> Option<String> {
        self.alpha_2.as_ref().map(alpha2_to_string)
    }

    pub fn alpha_3_str(&self) -> Option<String> {
        self.alpha_3.as_ref().map(alpha3_to_string)
    }
}

/// Extracted country match formatted for FinBERT prediction pipeline
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CountryMatch {
    pub entity: String,
    pub sub_type: String,
    pub value: String,
    pub canonical_name: String,
    pub country_code: Option<String>,
    pub alpha_2: Option<String>,
    pub is_historic: bool,
    pub match_type: MatchType,
    pub confidence: f32,
    pub start: usize,
    pub end: usize,
}
