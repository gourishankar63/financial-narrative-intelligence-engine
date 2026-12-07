use std::path::{Path, PathBuf};

use crate::aho::AhoMatcher;
use crate::loader::load_countries_from_json;
use crate::matcher::CountryLookupDatabase;

pub struct CountryDatabaseBuilder {
    json_path: Option<PathBuf>,
    entity_label: Option<String>,
    context_keywords: Option<Vec<String>>,
}

impl CountryDatabaseBuilder {
    pub fn new() -> Self {
        Self {
            json_path: None,
            entity_label: None,
            context_keywords: None,
        }
    }

    pub fn with_json_file<P: AsRef<Path>>(mut self, path: P) -> Self {
        self.json_path = Some(path.as_ref().to_path_buf());
        self
    }

    pub fn with_entity_label(mut self, label: String) -> Self {
        self.entity_label = Some(label);
        self
    }

    pub fn with_context_keywords(mut self, keywords: Vec<String>) -> Self {
        self.context_keywords = Some(keywords);
        self
    }

    pub fn build(self) -> Result<CountryLookupDatabase, Box<dyn std::error::Error>> {
        let path = self
            .json_path
            .ok_or_else(|| "JSON file path is required to build CountryLookupDatabase")?;

        let loaded = load_countries_from_json(path)?;
        let aho_matcher = AhoMatcher::build(loaded.aho_patterns)?;

        let mut db = CountryLookupDatabase::new(
            loaded.countries,
            loaded.exact_alias_index,
            loaded.context_only_index,
            aho_matcher,
            self.entity_label,
        );

        if let Some(kw) = self.context_keywords {
            db.context_keywords = kw;
        }

        Ok(db)
    }
}

impl Default for CountryDatabaseBuilder {
    fn default() -> Self {
        Self::new()
    }
}
