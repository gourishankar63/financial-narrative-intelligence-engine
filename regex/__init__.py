import os
import sys

for _p in sys.path:
    if _p and _p != os.path.dirname(os.path.dirname(__file__)):
        _candidate = os.path.join(_p, "regex")
        if os.path.isdir(_candidate) and _candidate != os.path.dirname(__file__):
            if _candidate not in __path__:
                __path__.append(_candidate)
            break

try:
    import regex._main as _pypi_main  # type: ignore

    for _attr in getattr(_pypi_main, "__all__", []):
        if _attr not in globals():
            globals()[_attr] = getattr(_pypi_main, _attr)
except Exception:
    pass

from regex.registry import (  # noqa: E402
    ALL_RULES,
    get_rules_as_dicts,
    get_rules_for_label,
    list_labels,
)

# Drop-in replacement for the inline CUSTOM_PATTERN_RULES list in predict.py
CUSTOM_PATTERN_RULES = get_rules_as_dicts()

__all__ = [
    "ALL_RULES",
    "CUSTOM_PATTERN_RULES",
    "get_rules_for_label",
    "get_rules_as_dicts",
    "list_labels",
]
if "_pypi_main" in locals():
    __all__.extend([_a for _a in getattr(_pypi_main, "__all__", []) if _a not in __all__])
