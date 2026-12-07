import unicodedata
from typing import List, Tuple

UNICODE_DASHES = {
    "\u2010": "-",
    "\u2011": "-",
    "\u2012": "-",
    "\u2013": "-",
    "\u2014": "-",
    "\u2015": "-",
    "\u2212": "-",
    "\ufe63": "-",
    "\uff0d": "-",
}

UNICODE_SINGLE_QUOTES = {"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "`": "'", "\u2032": "'"}

UNICODE_DOUBLE_QUOTES = {"\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"', "\u2033": '"'}

ZERO_WIDTH_CHARS = {"\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad"}

REPEATABLE_PUNCT = {"#", "-", "_", "=", "/", "&", ":", ".", ",", ";", "!"}


class TextNormalizer:
    """
    Conservative text normalizer and canonicalization engine for FinBERT NER.
    Normalizes formatting noise (Unicode dashes/quotes, repeated punctuation runs,
    excessive whitespace) while preserving meaningful characters (-, /, ., &, #, %, :, _)
    and building an exact character offset map from normalized text to original text.
    """

    def __init__(self, original_text: str):
        self.original_text = str(original_text) if original_text is not None else ""
        self.normalized_text, self.norm_to_orig = self._normalize_with_mapping()

    def _normalize_with_mapping(self) -> Tuple[str, List[int]]:
        orig_text = self.original_text
        if not orig_text:
            return "", [0]

        norm_chars: List[str] = []
        norm_to_orig: List[int] = []

        for i, ch in enumerate(orig_text):
            if ch in ZERO_WIDTH_CHARS:
                continue

            # Character substitutions
            if ch in UNICODE_DASHES:
                target = UNICODE_DASHES[ch]
            elif ch in UNICODE_SINGLE_QUOTES:
                target = UNICODE_SINGLE_QUOTES[ch]
            elif ch in UNICODE_DOUBLE_QUOTES:
                target = UNICODE_DOUBLE_QUOTES[ch]
            elif ch in ("\r", "\n", "\t", "\u00a0"):
                target = " "
            elif ch.isspace():
                target = " "
            else:
                norm_form = unicodedata.normalize("NFKC", ch)
                target = norm_form if norm_form else ch

            for c in target:
                if c == " ":
                    if not norm_chars or norm_chars[-1] == " ":
                        continue
                    norm_chars.append(" ")
                    norm_to_orig.append(i)
                elif c in REPEATABLE_PUNCT:
                    if norm_chars and norm_chars[-1] == c:
                        continue
                    norm_chars.append(c)
                    norm_to_orig.append(i)
                else:
                    norm_chars.append(c)
                    norm_to_orig.append(i)

        # Handle trailing space
        if norm_chars and norm_chars[-1] == " ":
            norm_chars.pop()
            norm_to_orig.pop()

        # End boundary index maps to len(orig_text)
        norm_to_orig.append(len(orig_text))

        normalized_text = "".join(norm_chars)
        return normalized_text, norm_to_orig

    def map_span(self, norm_start: int, norm_end: int) -> Tuple[int, int]:
        """
        Maps a character span [norm_start, norm_end] in normalized_text back
        to character offsets [orig_start, orig_end] in original_text.
        """
        if not self.norm_to_orig:
            return 0, 0
        max_idx = len(self.norm_to_orig) - 1
        norm_start = max(0, min(norm_start, max_idx))
        norm_end = max(0, min(norm_end, max_idx))
        if norm_start > norm_end:
            norm_start = norm_end
        orig_start = self.norm_to_orig[norm_start]
        orig_end = self.norm_to_orig[norm_end]
        return orig_start, orig_end

    def extract_original_span(self, norm_start: int, norm_end: int) -> str:
        """
        Extracts the exact substring from original_text corresponding to
        norm_start:norm_end in normalized_text.
        """
        orig_start, orig_end = self.map_span(norm_start, norm_end)
        return self.original_text[orig_start:orig_end]

    @classmethod
    def normalize(cls, text: str) -> Tuple[str, List[int], "TextNormalizer"]:
        """
        Convenience factory method.
        Returns (normalized_text, norm_to_orig, normalizer_instance).
        """
        inst = cls(text)
        return inst.normalized_text, inst.norm_to_orig, inst
