use aho_corasick::{AhoCorasick, AhoCorasickBuilder, MatchKind};

pub struct AhoMatcher {
    automaton: AhoCorasick,
    pattern_to_country: Vec<u16>,
}

impl AhoMatcher {
    pub fn build(patterns: Vec<(String, u16)>) -> Result<Self, Box<dyn std::error::Error>> {
        let mut string_patterns = Vec::with_capacity(patterns.len());
        let mut pattern_to_country = Vec::with_capacity(patterns.len());

        for (pattern_str, cid) in patterns {
            string_patterns.push(pattern_str);
            pattern_to_country.push(cid);
        }

        let automaton = AhoCorasickBuilder::new()
            .match_kind(MatchKind::LeftmostLongest)
            .build(&string_patterns)?;

        Ok(Self {
            automaton,
            pattern_to_country,
        })
    }

    /// Finds all pattern occurrences and validates word boundaries
    pub fn find_matches<'a>(&self, text: &'a str) -> Vec<(usize, usize, u16)> {
        let mut results = Vec::new();
        let bytes = text.as_bytes();
        let len = bytes.len();

        for mat in self.automaton.find_iter(text) {
            let start = mat.start();
            let end = mat.end();
            let pat_idx = mat.pattern().as_usize();

            if pat_idx >= self.pattern_to_country.len() {
                continue;
            }

            // Word Boundary Verification:
            // 1. Check preceding character
            if start > 0 {
                let prev = bytes[start - 1];
                if prev.is_ascii_alphanumeric() || prev == b'_' {
                    continue;
                }
            }

            // 2. Check succeeding character
            if end < len {
                let next = bytes[end];
                if next.is_ascii_alphanumeric() || next == b'_' {
                    continue;
                }
            }

            let country_id = self.pattern_to_country[pat_idx];
            results.push((start, end, country_id));
        }

        results
    }
}
