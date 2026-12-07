"""
lookup/partial_lookup.py
────────────────────────
Partial and fuzzy matching routines for candidate entity verification.
"""

from typing import Any, Dict, List, Optional, Tuple

from lookup.scorer import similarity_ratio


class FuzzyMatcher:
    """Evaluates candidate word tokens against entity alias dictionaries."""

    def __init__(self, vocabulary: List[Tuple[str, Dict[str, Any]]], threshold: float = 0.88):
        self.vocabulary = vocabulary
        self.threshold = threshold

    def match_word(self, word: str) -> Optional[Tuple[Dict[str, Any], float]]:
        if len(word) < 5:
            return None

        word_lower = word.lower()
        best_match = None
        best_score = 0.0

        for vocab_term, metadata in self.vocabulary:
            if abs(len(word_lower) - len(vocab_term)) > 2:
                continue

            score = similarity_ratio(word_lower, vocab_term)
            if score > best_score:
                best_score = score
                best_match = metadata

        if best_score >= self.threshold and best_match:
            return best_match, best_score

        return None
