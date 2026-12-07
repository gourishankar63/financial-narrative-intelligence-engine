use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum EntityType {
    Location,
    Country,
}

impl EntityType {
    pub fn as_str(&self) -> &'static str {
        match self {
            EntityType::Location => "LOCATION",
            EntityType::Country => "COUNTRY",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum MatchType {
    ExactHash,
    AhoCorasick,
    Fuzzy,
    ContextGated,
}

impl MatchType {
    pub fn as_str(&self) -> &'static str {
        match self {
            MatchType::ExactHash => "ExactHash",
            MatchType::AhoCorasick => "AhoCorasick",
            MatchType::Fuzzy => "Fuzzy",
            MatchType::ContextGated => "ContextGated",
        }
    }
}
