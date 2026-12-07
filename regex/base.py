"""
regex/base.py
─────────────
Core dataclass and priority enum for the FinBERT regex engine.

To add a new label:
  1. Create  regex/labels/<label_name>.py
  2. Define  RULES: List[RegexRule]  in that file
  3. Import it in  regex/registry.py  and add to ORDERED_LABEL_MODULES
"""

import re
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable, List, Optional


class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


@dataclass
class RegexRule:
    """
    A single regex rule for one entity label.

    Fields
    ------
    entity          : Label name exactly as it appears in labels.txt  (e.g. "EMAIL")
    pattern         : Raw regex string — compiled at registry load time
    priority        : Priority.HIGH | MEDIUM | LOW
                      HIGH  beats ML predictions in span conflicts
                      MEDIUM kept if no overlapping HIGH span
                      LOW   only if no overlap at all
    description     : Human-readable summary of what this pattern matches
    validator       : Optional callable(matched_string) -> bool
                      Allows semantic validation (Luhn check, IBAN mod-97, etc.)
    context_keywords: Optional list of lowercase keywords that MUST appear within
                      ±60 characters of the match for it to be accepted.
                      Use this for ambiguous patterns (e.g. 15-digit IMEI).
    flags           : re module flags; defaults to re.IGNORECASE | re.UNICODE
    sub_type        : Optional sub-type label for internal bookkeeping
                      (e.g. "IBAN", "SWIFT" within BANK_IDENTIFIER)
    """

    entity: str
    pattern: str
    priority: Priority
    description: str
    validator: Optional[Callable[[str], bool]] = None
    context_keywords: Optional[List[str]] = None
    flags: int = re.IGNORECASE | re.UNICODE
    sub_type: Optional[str] = None

    # Compiled pattern — populated by registry at load time, not by caller
    _compiled: Optional[re.Pattern] = field(default=None, init=False, repr=False)

    def compile(self) -> None:
        """Pre-compile the pattern. Called once by registry.py."""
        self._compiled = re.compile(self.pattern, self.flags)

    @property
    def compiled(self) -> re.Pattern:
        if self._compiled is None:
            self.compile()
        return self._compiled

    def to_dict(self) -> dict:
        """
        Convert to the dict format consumed by predict.py's
        extract_custom_patterns() loop.
        """
        return {
            "entity": self.entity,
            "sub_type": self.sub_type,
            "regex": self.pattern,
            "priority": self.priority.name,  # "HIGH" / "MEDIUM" / "LOW"
            "validator": self.validator,
            "context_keywords": self.context_keywords,
            "flags": self.flags,
        }
