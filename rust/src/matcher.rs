use std::collections::{HashMap, HashSet};

use strsim::normalized_damerau_levenshtein;

use crate::aho::AhoMatcher;
use crate::entity::{CountryEntry, CountryMatch};
use crate::entity_type::MatchType;

pub struct CountryLookupDatabase {
    pub countries: Vec<CountryEntry>,
    pub id_to_index: HashMap<u16, usize>,
    pub exact_alias_index: HashMap<String, u16>,
    pub context_only_index: HashMap<String, u16>,
    pub aho_matcher: AhoMatcher,
    pub fuzzy_vocabulary: Vec<(String, u16)>,
    pub entity_label: String,
    pub sub_type: String,
    pub context_keywords: Vec<String>,
}

impl CountryLookupDatabase {
    pub fn new(
        countries: Vec<CountryEntry>,
        exact_alias_index: HashMap<String, u16>,
        context_only_index: HashMap<String, u16>,
        aho_matcher: AhoMatcher,
        entity_label: Option<String>,
    ) -> Self {
        let mut id_to_index = HashMap::with_capacity(countries.len());
        for (idx, c) in countries.iter().enumerate() {
            id_to_index.insert(c.id, idx);
        }

        // Build fuzzy vocabulary (unique words >= 5 characters)
        let mut fuzzy_set = HashSet::new();
        let mut fuzzy_vocabulary = Vec::new();

        for (alias, cid) in &exact_alias_index {
            if alias.len() >= 5 && !alias.contains(' ') {
                if fuzzy_set.insert(alias.clone()) {
                    fuzzy_vocabulary.push((alias.clone(), *cid));
                }
            }
        }

        let context_keywords = vec![
            "origin".to_string(),
            "country".to_string(),
            "ctry".to_string(),
            "dest".to_string(),
            "destination".to_string(),
            "flag".to_string(),
            "nationality".to_string(),
            "nation".to_string(),
        ];

        Self {
            countries,
            id_to_index,
            exact_alias_index,
            context_only_index,
            aho_matcher,
            fuzzy_vocabulary,
            entity_label: entity_label.unwrap_or_else(|| "LOCATION".to_string()),
            sub_type: "COUNTRY".to_string(),
            context_keywords,
        }
    }

    pub fn get_country_by_id(&self, cid: u16) -> Option<&CountryEntry> {
        self.id_to_index.get(&cid).and_then(|&idx| self.countries.get(idx))
    }

    /// Single exact alias lookup
    pub fn lookup_exact(&self, query: &str) -> Option<CountryMatch> {
        let normalized = query.trim().to_lowercase();
        if let Some(&cid) = self.exact_alias_index.get(&normalized) {
            let entry = self.get_country_by_id(cid)?;
            return Some(CountryMatch {
                entity: self.entity_label.clone(),
                sub_type: self.sub_type.clone(),
                value: query.to_string(),
                canonical_name: entry.canonical_name.clone(),
                country_code: entry.alpha_3_str(),
                alpha_2: entry.alpha_2_str(),
                is_historic: entry.is_historic,
                match_type: MatchType::ExactHash,
                confidence: 1.0,
                start: 0,
                end: query.len(),
            });
        }
        None
    }

    /// Finds all countries in free text using Aho-Corasick, Context Gating, and Fuzzy Fallback
    pub fn find_in_text(&self, text: &str) -> Vec<CountryMatch> {
        let mut matches: Vec<CountryMatch> = Vec::new();
        let lower_text = text.to_lowercase();

        // ─── Pass 1: High-Speed Aho-Corasick Multi-Pattern Scan ────────────────
        let aho_matches = self.aho_matcher.find_matches(&lower_text);
        for (start, end, cid) in aho_matches {
            let raw_value = &text[start..end];
            // Anti-false-positive check: tokens <= 3 characters (e.g. USA, GBR, DEU) MUST be uppercase
            // in the original text to prevent false positives from common lowercase words or prepositions.
            if raw_value.len() <= 3 && !raw_value.chars().all(|c| c.is_ascii_uppercase()) {
                continue;
            }

            if let Some(entry) = self.get_country_by_id(cid) {
                matches.push(CountryMatch {
                    entity: self.entity_label.clone(),
                    sub_type: self.sub_type.clone(),
                    value: raw_value.to_string(),
                    canonical_name: entry.canonical_name.clone(),
                    country_code: entry.alpha_3_str(),
                    alpha_2: entry.alpha_2_str(),
                    is_historic: entry.is_historic,
                    match_type: MatchType::AhoCorasick,
                    confidence: 1.0,
                    start,
                    end,
                });
            }
        }

        // ─── Pass 2: Context-Gated Alpha-2 / Colliding Code Matcher ───────────
        // Matches tokens like "ORIGIN: SY", "COUNTRY: TR", "PORT OF BUSAN SG"
        for (ctx_alias, &cid) in &self.context_only_index {
            let mut search_from = 0;
            while let Some(rel_pos) = lower_text[search_from..].find(ctx_alias.as_str()) {
                let start = search_from + rel_pos;
                let end = start + ctx_alias.len();
                search_from = end;

                // Word boundary check (strict: cannot be attached to / or - as in LC/HDFC or PI-1234)
                let bytes = text.as_bytes();
                if start > 0 && (bytes[start - 1].is_ascii_alphanumeric() || bytes[start - 1] == b'_' || bytes[start - 1] == b'/' || bytes[start - 1] == b'-') {
                    continue;
                }
                if end < bytes.len() && (bytes[end].is_ascii_alphanumeric() || bytes[end] == b'_' || bytes[end] == b'/' || bytes[end] == b'-') {
                    continue;
                }

                // Strict uppercase check for short context-only codes (e.g. "SY", "SG", "US", "TR")
                let raw_val = &text[start..end];
                if ctx_alias.len() <= 3 && !raw_val.chars().all(|c| c.is_ascii_uppercase()) {
                    continue;
                }

                // Anti-collision: trade abbreviations (LC, BL, CO, PL, NO, ID, CIN, BOL) followed by qualifiers or punctuation
                let following_slice = lower_text[end..].trim_start();
                if (ctx_alias == "lc" || ctx_alias == "bl" || ctx_alias == "co" || ctx_alias == "pl" || ctx_alias == "no" || ctx_alias == "id" || ctx_alias == "cin" || ctx_alias == "bol")
                    && (following_slice.starts_with(':') || following_slice.starts_with('-') || following_slice.starts_with("ref") || following_slice.starts_with("no") || following_slice.starts_with("num") || following_slice.starts_with("date") || following_slice.starts_with("amount")) {
                    continue;
                }

                // Check preceding context window (-25 chars preceding the code)
                let win_start = start.saturating_sub(25);
                let prefix_slice = &lower_text[win_start..start];

                if ctx_alias == "id" && (prefix_slice.contains("national") || prefix_slice.contains("tax") || prefix_slice.contains("voter") || prefix_slice.contains("user")) {
                    continue;
                }

                let has_context = self.context_keywords.iter().any(|kw| prefix_slice.contains(kw));
                if !has_context {
                    continue;
                }

                // Check if already covered by an existing match
                if matches.iter().any(|m| m.start <= start && m.end >= end) {
                    continue;
                }

                if let Some(entry) = self.get_country_by_id(cid) {
                    matches.push(CountryMatch {
                        entity: self.entity_label.clone(),
                        sub_type: self.sub_type.clone(),
                        value: text[start..end].to_string(),
                        canonical_name: entry.canonical_name.clone(),
                        country_code: entry.alpha_3_str(),
                        alpha_2: entry.alpha_2_str(),
                        is_historic: entry.is_historic,
                        match_type: MatchType::ContextGated,
                        confidence: 0.98,
                        start,
                        end,
                    });
                }
            }
        }

        // ─── Pass 3: Strict Zero-False-Positive Fuzzy Matcher ─────────────────
        // Only evaluates words >= 5 characters that are not already covered by a match
        let words = Self::extract_word_spans(text);
        for (w_start, w_end, raw_word) in words {
            if raw_word.len() < 5 {
                continue;
            }

            // Skip if already consumed
            if matches.iter().any(|m| m.start <= w_start && m.end >= w_end) {
                continue;
            }

            let word_lower = raw_word.to_lowercase();
            // Skip common banking / trade terms
            if Self::is_banking_stopword(&word_lower) {
                continue;
            }

            let mut best_sim = 0.0f64;
            let mut best_cid = None;

            for (vocab_word, cid) in &self.fuzzy_vocabulary {
                // Quick length difference check: length delta must be <= 2
                let len_diff = (word_lower.len() as isize - vocab_word.len() as isize).abs();
                if len_diff > 2 {
                    continue;
                }

                let sim = normalized_damerau_levenshtein(&word_lower, vocab_word);
                if sim > best_sim {
                    best_sim = sim;
                    best_cid = Some(*cid);
                }
            }

            // Strict threshold: >= 0.88 similarity
            if best_sim >= 0.88 {
                if let Some(cid) = best_cid {
                    if let Some(entry) = self.get_country_by_id(cid) {
                        matches.push(CountryMatch {
                            entity: self.entity_label.clone(),
                            sub_type: self.sub_type.clone(),
                            value: text[w_start..w_end].to_string(),
                            canonical_name: entry.canonical_name.clone(),
                            country_code: entry.alpha_3_str(),
                            alpha_2: entry.alpha_2_str(),
                            is_historic: entry.is_historic,
                            match_type: MatchType::Fuzzy,
                            confidence: (best_sim as f32).min(0.95),
                            start: w_start,
                            end: w_end,
                        });
                    }
                }
            }
        }

        // Sort by start offset
        matches.sort_by_key(|m| m.start);
        matches
    }

    fn extract_word_spans(text: &str) -> Vec<(usize, usize, &str)> {
        let mut words = Vec::new();
        let bytes = text.as_bytes();
        let mut in_word = false;
        let mut start = 0;

        for (i, &b) in bytes.iter().enumerate() {
            let is_word_char = b.is_ascii_alphabetic();
            if is_word_char && !in_word {
                in_word = true;
                start = i;
            } else if !is_word_char && in_word {
                in_word = false;
                words.push((start, i, &text[start..i]));
            }
        }
        if in_word {
            words.push((start, bytes.len(), &text[start..bytes.len()]));
        }
        words
    }

    fn is_banking_stopword(word: &str) -> bool {
        matches!(
            word,
            "invoice"
                | "payment"
                | "transfer"
                | "charges"
                | "settlement"
                | "account"
                | "contract"
                | "goods"
                | "vessel"
                | "freight"
                | "notify"
                | "commercial"
                | "amount"
                | "credit"
                | "remittance"
                | "order"
                | "quantity"
                | "delivery"
                | "carrier"
                | "shipping"
        )
    }
}
